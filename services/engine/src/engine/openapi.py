"""Print the engine's OpenAPI document: `python -m engine.openapi > openapi.json`."""

import json

from engine import create_app


def render() -> str:
    return json.dumps(create_app().openapi(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(render(), end="")
