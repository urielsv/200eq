"""RFC 9457 problem+json errors."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

PROBLEM_JSON = "application/problem+json"


class ProblemError(Exception):
    def __init__(self, status: int, title: str, type_: str, **extensions: Any) -> None:
        super().__init__(title)
        self.status = status
        self.title = title
        self.type = type_
        self.extensions = extensions


def problem(
    status: int,
    title: str,
    type_: str = "about:blank",
    headers: Mapping[str, str] | None = None,
    **ext: Any,
) -> JSONResponse:
    body = {"type": type_, "title": title, "status": status, **ext}
    return JSONResponse(body, status_code=status, media_type=PROBLEM_JSON, headers=headers)


def install(app: FastAPI) -> None:
    @app.exception_handler(ProblemError)
    async def _problem(_: Request, exc: ProblemError) -> JSONResponse:  # pyright: ignore[reportUnusedFunction]
        return problem(exc.status, exc.title, exc.type, **exc.extensions)

    @app.exception_handler(RequestValidationError)
    async def _invalid(_: Request, exc: RequestValidationError) -> JSONResponse:  # pyright: ignore[reportUnusedFunction]
        errors = [{"loc": list(e["loc"]), "msg": e["msg"], "type": e["type"]} for e in exc.errors()]
        return problem(422, "Request body is invalid", "/problems/invalid-request", errors=errors)

    @app.exception_handler(HTTPException)
    async def _http(_: Request, exc: HTTPException) -> JSONResponse:  # pyright: ignore[reportUnusedFunction]
        return problem(exc.status_code, str(exc.detail), headers=exc.headers)
