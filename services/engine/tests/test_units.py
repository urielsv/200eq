import pytest

from engine import db_to_gain


def test_zero_db_is_unity_gain() -> None:
    assert db_to_gain(0.0) == 1.0


def test_minus_six_db_is_about_half_amplitude() -> None:
    assert db_to_gain(-6.0206) == pytest.approx(0.5, abs=1e-4)
