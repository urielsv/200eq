"""PairwiseGP preference model and EUBO pair selection (ADR-0002, ADR-0005)."""

from __future__ import annotations

import logging
import math
import threading
import warnings
from dataclasses import dataclass
from typing import Literal, cast

import numpy as np
import torch
from botorch.acquisition.acquisition import AcquisitionFunction
from botorch.acquisition.analytic import PosteriorMean
from botorch.acquisition.preference import AnalyticExpectedUtilityOfBestOption
from botorch.exceptions.errors import ModelFittingError
from botorch.exceptions.warnings import BadInitialCandidatesWarning, OptimizationWarning
from botorch.fit import fit_gpytorch_mll  # pyright: ignore[reportUnknownVariableType]
from botorch.models.pairwise_gp import PairwiseGP, PairwiseLaplaceMarginalLogLikelihood
from botorch.models.transforms.input import Normalize
from botorch.optim import optimize_acqf as _optimize_acqf  # pyright: ignore[reportUnknownVariableType]
from scipy.stats import qmc

from engine.models import Candidate, HistoryEntry
from engine.space import SPACE, Point, jnd_distance

Pairing = Literal["free", "incumbent"]

log = logging.getLogger(__name__)


class FitFailedError(Exception):
    """The history does not support a model fit (e.g. too few distinct Candidates)."""


DTYPE = torch.float64
# Raw model space: dB for gains, octaves (log2 Hz) for the presence centre.
BOUNDS = torch.tensor(
    [
        [math.log2(p.lo) if p.scale == "log2" else p.lo for p in SPACE],
        [math.log2(p.hi) if p.scale == "log2" else p.hi for p in SPACE],
    ],
    dtype=DTYPE,
)
POOL_SIZE = 512
TOP_K = 48
RESTARTS = 6
RAW_SAMPLES = 256

# Seeding uses global numpy/torch RNG state (PairwiseGP warm-starts its Laplace solver from
# np.random), so model work is serialised per process. Requests are short; see ADR-0002.
_LOCK = threading.Lock()
torch.set_num_threads(1)


def optimize_acqf(acq: AcquisitionFunction, q: int) -> tuple[torch.Tensor, torch.Tensor | None]:
    """Multi-start L-BFGS over the fixed bounds (typed wrapper around BoTorch's optimizer)."""
    return _optimize_acqf(  # pyright: ignore[reportUnknownVariableType]
        acq, bounds=BOUNDS, q=q, num_restarts=RESTARTS, raw_samples=RAW_SAMPLES
    )


def encode(c: Candidate | Point) -> list[float]:
    values = c if isinstance(c, dict) else c.model_dump()
    return [
        math.log2(values[p.name]) if p.scale == "log2" else float(values[p.name]) for p in SPACE
    ]


def decode(x: torch.Tensor) -> Point:
    point: Point = {}
    values = cast(list[float], x.tolist())  # pyright: ignore[reportUnknownMemberType]
    for p, v in zip(SPACE, values, strict=True):
        raw = 2.0**v if p.scale == "log2" else v
        point[p.name] = min(p.hi, max(p.lo, round(raw, p.decimals)))
    return point


def training_data(history: list[HistoryEntry]) -> tuple[torch.Tensor, torch.Tensor]:
    """Unique datapoints and [winner, loser] index pairs. Inaudible enters as both orders."""
    index: dict[tuple[float, ...], int] = {}
    rows: list[list[float]] = []

    def idx(c: Candidate) -> int:
        key = tuple(encode(c))
        if key not in index:
            index[key] = len(rows)
            rows.append(list(key))
        return index[key]

    comparisons: list[list[int]] = []
    for e in history:
        a, b = idx(e.a), idx(e.b)
        if e.answer == "a":
            comparisons.append([a, b])
        elif e.answer == "b":
            comparisons.append([b, a])
        else:
            comparisons += [[a, b], [b, a]]
    return torch.tensor(rows, dtype=DTYPE), torch.tensor(comparisons, dtype=torch.long)


def fit(history: list[HistoryEntry]) -> PairwiseGP:
    x, comparisons = training_data(history)
    model = PairwiseGP(x, comparisons, input_transform=Normalize(d=len(SPACE), bounds=BOUNDS))
    mll = PairwiseLaplaceMarginalLogLikelihood(model.likelihood, model)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", OptimizationWarning)
        try:
            fit_gpytorch_mll(mll)
        except (ModelFittingError, RuntimeError) as err:
            raise FitFailedError(str(err)) from err
    for w in caught:
        if issubclass(w.category, OptimizationWarning):
            log.warning("PairwiseGP fit did not fully converge: %s", w.message)
    model.eval()
    return model


def _pool(seed: int) -> torch.Tensor:
    u = qmc.Sobol(d=len(SPACE), scramble=True, rng=np.random.default_rng(seed)).random(POOL_SIZE)
    lo, hi = BOUNDS
    return lo + torch.tensor(u, dtype=DTYPE) * (hi - lo)


def _incumbent(model: PairwiseGP, pool: torch.Tensor) -> torch.Tensor:
    """Posterior-mean argmax over the pool and the heard Candidates, refined by L-BFGS."""
    acq = PosteriorMean(model)
    heard = model.datapoints
    assert heard is not None
    candidates = torch.cat([pool, heard])
    with torch.no_grad():
        best = candidates[acq(candidates.unsqueeze(1)).argmax()]
    refined, value = optimize_acqf(acq, q=1)
    with torch.no_grad():
        if value is not None and acq(best.view(1, 1, -1)).item() > value.item():
            return best
    return refined.squeeze(0)


def _farthest_first(pool: torch.Tensor, x: torch.Tensor) -> torch.Tensor:
    """Pool points ordered by normalised distance from x, farthest first."""
    dist = ((pool - x) / (BOUNDS[1] - BOUNDS[0])).square().sum(dim=-1)
    return pool[torch.argsort(dist, descending=True)]


@dataclass(frozen=True)
class Proposal:
    a: Point
    b: Point
    incumbent: Point


def _first_separated(
    pairs: list[tuple[torch.Tensor, torch.Tensor]], s: float
) -> tuple[Point, Point]:
    for x1, x2 in pairs:
        a, b = decode(x1), decode(x2)
        if jnd_distance(a, b) >= s:
            return a, b
    raise RuntimeError("no Candidate pair satisfies the separation constraint")


def propose(history: list[HistoryEntry], seed: int, pairing: Pairing, s: float) -> Proposal:
    with _LOCK, warnings.catch_warnings():
        # A flat posterior (e.g. only Inaudible answers) legitimately has no non-zero EUBO.
        warnings.simplefilter("ignore", BadInitialCandidatesWarning)
        torch.manual_seed(seed % 2**63)  # pyright: ignore[reportUnknownMemberType]
        np.random.seed(seed % 2**32)
        model = fit(history)
        pool = _pool(seed)
        inc = _incumbent(model, pool)

        if pairing == "incumbent":
            acq = AnalyticExpectedUtilityOfBestOption(model, previous_winner=inc.unsqueeze(0))
            best, _ = optimize_acqf(acq, q=1)
            with torch.no_grad():
                ranked = pool[acq(pool.unsqueeze(1)).argsort(descending=True)]
            far = _farthest_first(pool, inc)
            challengers = [best.squeeze(0), *ranked, *far]
            pairs = [(inc, c) for c in challengers]
        else:
            acq = AnalyticExpectedUtilityOfBestOption(model)
            best, _ = optimize_acqf(acq, q=2)
            with torch.no_grad():
                mean = PosteriorMean(model)(pool.unsqueeze(1))
                top = pool[mean.argsort(descending=True)[:TOP_K]]
                i, j = torch.triu_indices(TOP_K, TOP_K, offset=1)
                xs = torch.stack([top[i], top[j]], dim=1)
                order = acq(xs).argsort(descending=True)
            pairs = [(best[0], best[1]), *((xs[k, 0], xs[k, 1]) for k in order)]
            # Guaranteed fallback: the incumbent against the pool, farthest first.
            far = _farthest_first(pool, inc)
            pairs += [(inc, c) for c in far]

        a, b = _first_separated(pairs, s)
        return Proposal(a=a, b=b, incumbent=decode(inc))
