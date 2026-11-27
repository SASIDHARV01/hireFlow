import logging
import re
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from starlette.responses import Response

from app.core.config import settings


logger = logging.getLogger(__name__)
REQUEST_ID_HEADER = "X-Request-ID"
REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def get_request_id(request: Request) -> str:
    request_id = getattr(request.state, "request_id", None)
    if request_id:
        return request_id

    supplied = request.headers.get(REQUEST_ID_HEADER)
    if supplied and REQUEST_ID_PATTERN.fullmatch(supplied):
        request_id = supplied
    else:
        request_id = uuid4().hex

    request.state.request_id = request_id
    return request_id


def error_response(
    request: Request,
    *,
    status_code: int,
    detail,
    headers=None,
) -> JSONResponse:
    request_id = get_request_id(request)
    response = JSONResponse(
        status_code=status_code,
        content={"detail": detail, "request_id": request_id},
        headers=headers,
    )
    response.headers[REQUEST_ID_HEADER] = request_id
    return response


async def http_exception_handler(
    request: Request,
    exc: HTTPException,
) -> JSONResponse:
    return error_response(
        request,
        status_code=exc.status_code,
        detail=exc.detail,
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    errors = [
        {
            "type": error["type"],
            "loc": list(error["loc"]),
            "msg": error["msg"],
        }
        for error in exc.errors()
    ]
    return error_response(
        request,
        status_code=422,
        detail=errors,
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    detail = (
        f"{type(exc).__name__}: {exc}"
        if settings.debug
        else "Internal server error."
    )
    return error_response(
        request,
        status_code=500,
        detail=detail,
    )


async def request_logging_middleware(
    request: Request,
    call_next,
) -> Response:
    request_id = get_request_id(request)
    started = perf_counter()

    try:
        response = await call_next(request)
    except Exception as exc:
        logger.error(
            "Unhandled application exception",
            extra={
                "event": "request_failed",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "duration_ms": round((perf_counter() - started) * 1000, 2),
                "error_type": type(exc).__name__,
            },
            exc_info=settings.debug,
        )
        if settings.debug:
            raise
        return await unhandled_exception_handler(request, exc)

    response.headers[REQUEST_ID_HEADER] = request_id
    status_code = response.status_code
    level = (
        logging.ERROR
        if status_code >= 500
        else logging.WARNING
        if status_code >= 400
        else logging.INFO
    )
    logger.log(
        level,
        "Request completed",
        extra={
            "event": "request_completed",
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": status_code,
            "duration_ms": round((perf_counter() - started) * 1000, 2),
        },
    )
    return response


def configure_error_handling(app: FastAPI) -> None:
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )
    app.add_exception_handler(Exception, unhandled_exception_handler)
    app.middleware("http")(request_logging_middleware)
