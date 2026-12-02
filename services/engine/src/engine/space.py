"""The Personal Layer search space (ADR-0003) and distances measured in JNDs."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

Scale = Literal["linear", "log2"]


@dataclass(frozen=True)
class TuningParameter:
    name: str
    lo: float
    hi: float
    jnd: float
    """Initial Just-Noticeable Difference, in dB (linear) or octaves (log2)."""
    scale: Scale = "linear"
    decimals: int = 1

    def from_unit(self, u: float) -> float:
        if self.scale == "log2":
            value = self.lo * 2 ** (u * math.log2(self.hi / self.lo))
        else:
            value = self.lo + u * (self.hi - self.lo)
        return min(self.hi, max(self.lo, round(value, self.decimals)))

    def in_jnds(self, a: float, b: float) -> float:
        delta = math.log2(a / b) if self.scale == "log2" else a - b
        return delta / self.jnd


SPACE: tuple[TuningParameter, ...] = (
    TuningParameter("bass_db", -6.0, 6.0, 1.0),
    TuningParameter("presence_db", -4.0, 4.0, 1.0),
    TuningParameter("presence_hz", 2000.0, 5000.0, 0.35, scale="log2", decimals=0),
    TuningParameter("treble_db", -4.0, 4.0, 1.0),
    TuningParameter("balance_db", -2.0, 2.0, 0.5),
)

Point = dict[str, float]


def from_unit(u: list[float]) -> Point:
    return {p.name: p.from_unit(x) for p, x in zip(SPACE, u, strict=True)}


def jnd_distance(a: Point, b: Point) -> float:
    """Euclidean distance with every Tuning Parameter measured in its own JND units."""
    return math.sqrt(sum(p.in_jnds(a[p.name], b[p.name]) ** 2 for p in SPACE))
