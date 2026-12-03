"""The Session policy: warm-up, EUBO pairs, repeats, adaptive separation and stopping."""

from __future__ import annotations

import hashlib
from collections.abc import Sequence

import numpy as np

from engine import gp
from engine.models import (
    Answer,
    Candidate,
    ComparisonResponse,
    ConvergedResponse,
    HistoryEntry,
    NextRequest,
    ParameterInsight,
    ProfileInsights,
    StopReason,
)
from engine.sampler import warmup_pair
from engine.space import SPACE, Point

WARMUP_PAIRS = 4
CAP = 30
MIN_COMPARISONS = 10
EPSILON = 0.1
"""g threshold in latent-utility units (ADR-0008); tuned on synthetic listeners (#25)."""
STABLE_JND = 0.5
STABLE_WINDOW = 3
REPEATS = {8: 4, 16: 12}
"""History position -> earlier position it replays with A and B swapped."""

S_MIN = 1.0
S_MAX = 6.0
"""Upper bound so a run of Inaudible answers can't demand pairs the space cannot hold."""
S_WIDEN = 1.4
S_DECAY = 0.9

AGREES = {("a", "b"), ("b", "a"), ("inaudible", "inaudible")}


def history_seed(history: Sequence[HistoryEntry]) -> int:
    """A stable seed derived from the history, so identical histories give identical answers."""
    canonical = "[" + ",".join(e.model_dump_json(by_alias=True) for e in history) + "]"
    return int.from_bytes(hashlib.sha256(canonical.encode()).digest()[:8], "big")


def separation(answers: Sequence[Answer | str]) -> float:
    """Minimum Candidate separation in JNDs (ADR-0005)."""
    s = S_MIN
    for answer in answers:
        s = min(S_MAX, s * S_WIDEN) if answer == "inaudible" else max(S_MIN, s * S_DECAY)
    return s


def consistency(history: Sequence[HistoryEntry]) -> float | None:
    """Agreement rate on repeated pairs that were actually replayed swapped."""
    checks: list[bool] = []
    for position, original in REPEATS.items():
        if position >= len(history):
            continue
        rep, orig = history[position], history[original]
        if rep.a == orig.b and rep.b == orig.a:
            checks.append((orig.answer, rep.answer) in AGREES)
    return sum(checks) / len(checks) if checks else None


def _moved_jnds(a: Point, b: Point) -> float:
    """Largest single-parameter move between two points, in JNDs."""
    return max(abs(p.in_jnds(a[p.name], b[p.name])) for p in SPACE)


def should_stop(history: Sequence[HistoryEntry], g: float, incumbent: Point) -> bool:
    """ADR-0008: n >= 10, g < eps on 2 consecutive steps, incumbent stable over the last 3."""
    n = len(history)
    if n < MIN_COMPARISONS:
        return False
    last = history[-1]
    if g >= EPSILON or last.expected_improvement is None or last.expected_improvement >= EPSILON:
        return False
    previous = [e.incumbent for e in history[-STABLE_WINDOW:]]
    if any(p is None for p in previous):
        return False
    return all(_moved_jnds(incumbent, p.model_dump()) < STABLE_JND for p in previous if p)


def _shuffle(seed: int, first: Point, second: Point) -> tuple[Candidate, Candidate]:
    if np.random.default_rng(seed).random() < 0.5:
        first, second = second, first
    return Candidate.model_validate(first), Candidate.model_validate(second)


def _converged(
    history: Sequence[HistoryEntry], fitted: gp.Fitted | None, reason: StopReason
) -> ConvergedResponse:
    insights = None
    if fitted is not None:
        profile = Candidate.model_validate(fitted.incumbent_point)
        raw = gp.insights(fitted)
        insights = ProfileInsights.model_validate(
            {k: ParameterInsight.model_validate(vars(v)) for k, v in raw.items()}
        )
    else:
        # No model: fall back to the last incumbent the listener heard, else the Base EQ alone.
        echoed = next((e.incumbent for e in reversed(history) if e.incumbent), None)
        profile = echoed or Candidate(
            bass_db=0, presence_db=0, presence_hz=3000, treble_db=0, balance_db=0
        )
    return ConvergedResponse(
        profile=profile,
        insights=insights,
        consistency=consistency(history),
        stop_reason=reason,
        comparisons=len(history),
    )


def next_step(req: NextRequest) -> ComparisonResponse | ConvergedResponse:
    history = req.history
    n = len(history)
    seed = history_seed(history)

    if n < WARMUP_PAIRS:
        a, b = _shuffle(seed, *warmup_pair(n))
        return ComparisonResponse(a=a, b=b)

    with gp.seeded(seed):
        try:
            fitted = gp.fit_state(list(history), seed)
        except gp.FitFailedError:
            fitted = None

        if fitted is not None and should_stop(history, fitted.g, fitted.incumbent_point):
            return _converged(history, fitted, "converged")
        if n >= CAP:
            return _converged(history, fitted, "cap")
        if fitted is None:
            # Not enough distinct evidence yet: keep exploring with a space-filling pair.
            a, b = _shuffle(seed, *warmup_pair(n))
            return ComparisonResponse(a=a, b=b)

        inc = Candidate.model_validate(fitted.incumbent_point)
        g = round(fitted.g, 6)
        if n in REPEATS:
            original = history[REPEATS[n]]
            return ComparisonResponse(
                a=original.b,
                b=original.a,
                repeat_of=REPEATS[n],
                incumbent=inc,
                expected_improvement=g,
            )
        s = separation([e.answer for e in history])
        a, b = _shuffle(seed, *gp.choose_pair(fitted, req.config.pairing, s))
        return ComparisonResponse(a=a, b=b, incumbent=inc, expected_improvement=g)
