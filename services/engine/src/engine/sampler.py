"""Space-filling warm-up pairs: scrambled Sobol points, kept at least one JND apart."""

from __future__ import annotations

import hashlib
from functools import cache

import numpy as np
from scipy.stats import qmc

from engine.models import MAX_HISTORY, Candidate, HistoryEntry
from engine.space import SPACE, Point, from_unit, jnd_distance

SOBOL_SEED = 200
MIN_SEPARATION_JND = 1.0


@cache
def _pairs() -> tuple[tuple[Point, Point], ...]:
    points = qmc.Sobol(
        d=len(SPACE), scramble=True, rng=np.random.default_rng(SOBOL_SEED)
    ).random_base2(m=8)
    candidates = [from_unit(row.tolist()) for row in points]
    pairs = [
        (a, b)
        for a, b in zip(candidates[0::2], candidates[1::2], strict=True)
        if jnd_distance(a, b) >= MIN_SEPARATION_JND
    ]
    assert len(pairs) > MAX_HISTORY
    return tuple(pairs)


def history_seed(history: list[HistoryEntry]) -> int:
    """A stable seed derived from the history, so identical histories give identical answers."""
    canonical = "[" + ",".join(e.model_dump_json(by_alias=True) for e in history) + "]"
    return int.from_bytes(hashlib.sha256(canonical.encode()).digest()[:8], "big")


def next_pair(history: list[HistoryEntry]) -> tuple[Candidate, Candidate]:
    first, second = _pairs()[len(history)]
    rng = np.random.default_rng(history_seed(history))
    if rng.random() < 0.5:
        first, second = second, first
    return Candidate.model_validate(first), Candidate.model_validate(second)
