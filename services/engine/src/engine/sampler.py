"""Space-filling warm-up pairs: scrambled Sobol points, kept at least one JND apart."""

from __future__ import annotations

from functools import cache

import numpy as np
from scipy.stats import qmc

from engine.models import MAX_HISTORY
from engine.space import SPACE, Point, from_unit, jnd_distance

SOBOL_SEED = 200
MIN_SEPARATION_JND = 1.0


@cache
def _pairs() -> tuple[tuple[Point, Point], ...]:
    sobol = qmc.Sobol(d=len(SPACE), scramble=True, rng=np.random.default_rng(SOBOL_SEED))
    candidates = [from_unit(row.tolist()) for row in sobol.random_base2(m=8)]
    pairs = [
        (a, b)
        for a, b in zip(candidates[0::2], candidates[1::2], strict=True)
        if jnd_distance(a, b) >= MIN_SEPARATION_JND
    ]
    assert len(pairs) > MAX_HISTORY
    return tuple(pairs)


def warmup_pair(index: int) -> tuple[Point, Point]:
    return _pairs()[index]
