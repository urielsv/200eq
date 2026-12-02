"""Unit conversions shared by the engine."""


def db_to_gain(db: float) -> float:
    """Convert a level change in decibels to a linear amplitude factor."""
    return float(10 ** (db / 20))
