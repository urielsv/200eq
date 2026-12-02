"""FastAPI application: a stateless preference engine (ADR-0002)."""

from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from engine import problems
from engine.models import ComparisonResponse, Health, NextRequest
from engine.problems import PROBLEM_JSON, ProblemError
from engine.sampler import next_pair

ENGINE_VERSION = "0.1.0"
DEFAULT_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"

_PROBLEM: dict[str, Any] = {"content": {PROBLEM_JSON: {}}}


def create_app() -> FastAPI:
    app = FastAPI(title="200eq engine", version=ENGINE_VERSION, separate_input_output_schemas=False)
    origins = os.environ.get("ENGINE_CORS_ORIGINS", DEFAULT_ORIGINS).split(",")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in origins if o.strip()],
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )
    problems.install(app)

    @app.get("/healthz", response_model_by_alias=True)
    def healthz() -> Health:  # pyright: ignore[reportUnusedFunction]
        return Health(engine_version=ENGINE_VERSION)

    @app.post(
        "/v1/next",
        response_model_by_alias=True,
        responses={409: {"description": "Unknown engineVersion", **_PROBLEM}, 422: _PROBLEM},
    )
    def next_comparison(req: NextRequest) -> ComparisonResponse:  # pyright: ignore[reportUnusedFunction]
        if req.engine_version != ENGINE_VERSION:
            raise ProblemError(
                409,
                "Engine version mismatch",
                "/problems/engine-version-mismatch",
                engineVersion=ENGINE_VERSION,
            )
        a, b = next_pair(req.history)
        return ComparisonResponse(a=a, b=b)

    return app
