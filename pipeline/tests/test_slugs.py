from eqpipeline import model_slug


def test_slug_is_lowercase_and_hyphenated() -> None:
    assert model_slug("Moondrop Blessing 3") == "moondrop-blessing-3"


def test_slug_strips_accents_and_symbols() -> None:
    assert model_slug("Sennheiser HD 600 (Ø-pads)") == "sennheiser-hd-600-o-pads"
