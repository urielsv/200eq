from pathlib import Path

from engine.openapi import render

COMMITTED = Path(__file__).parents[3] / "packages/core/src/engine/openapi.json"


def test_committed_openapi_matches_engine() -> None:
    """The web client's types are generated from this file; regenerate with `pnpm gen:api`."""
    assert COMMITTED.read_text() == render()
