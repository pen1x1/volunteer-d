from __future__ import annotations

import logging
from typing import Any

from fastapi import HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.application.common.exceptions import (
    ApplicationError,
    AuthenticationError,
    NotFoundError,
    ValidationError,
)
from app.core.logging import request_id_ctx

logger = logging.getLogger(__name__)


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: Any | None = None
    request_id: str | None = None


def _payload(code: str, message: str, details: Any | None = None) -> dict[str, Any]:
    return ErrorResponse(
        code=code,
        message=message,
        details=details,
        request_id=request_id_ctx.get(),
    ).model_dump()


async def application_error_handler(request: Request, exc: ApplicationError) -> JSONResponse:
    if isinstance(exc, AuthenticationError):
        code, http_status = "authentication_error", status.HTTP_401_UNAUTHORIZED
    elif isinstance(exc, NotFoundError):
        code, http_status = "not_found", status.HTTP_404_NOT_FOUND
    elif isinstance(exc, ValidationError):
        code, http_status = "validation_error", status.HTTP_400_BAD_REQUEST
    else:
        code, http_status = "application_error", status.HTTP_400_BAD_REQUEST

    return JSONResponse(status_code=http_status, content=_payload(code, str(exc) or code))


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    code_map = {
        400: "bad_request",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        409: "conflict",
        422: "unprocessable_entity",
    }
    code = code_map.get(exc.status_code, f"http_{exc.status_code}")
    message = exc.detail if isinstance(exc.detail, str) else "HTTP error"
    details = None if isinstance(exc.detail, str) else exc.detail
    return JSONResponse(
        status_code=exc.status_code,
        content=_payload(code, message, details),
        headers=exc.headers,
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=_payload("validation_error", "Request payload is invalid", exc.errors()),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_payload("internal_error", "Внутренняя ошибка сервера"),
    )
