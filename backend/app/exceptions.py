import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

logger = logging.getLogger(__name__)


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


class APIError(HTTPException):
    def __init__(self, status: int, code: str, message: str, headers=None):
        super().__init__(status, message, headers)
        self.code = code


def error_response(status, code, message, headers=None):
    return JSONResponse(
        {"error": {"code": code, "message": message}}, status, headers=headers
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def handle_http(request: Request, exc: HTTPException):
        if isinstance(exc, APIError):
            return error_response(exc.status_code, exc.code, exc.detail, exc.headers)
        message = "Malformed request." if exc.status_code == 400 else "Request could not be completed."
        return error_response(exc.status_code, f"HTTP_{exc.status_code}", message, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def handle_validation(request: Request, exc: RequestValidationError):
        return error_response(422, "INVALID_REQUEST", "Request validation failed.")

class SafeServerErrors:
    """Handle unexpected failures before the server logs raw exception details."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = False

        async def track_response(message):
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, receive, track_response)
        except Exception as exc:
            logger.error("Unexpected request failure (%s)", type(exc).__name__)
            if started:
                raise RuntimeError("Response delivery failed.") from None
            response = error_response(500, "INTERNAL_ERROR", "An unexpected error occurred.")
            await response(scope, receive, send)


def errors(*codes: int) -> dict:
    return {code: {"model": ErrorResponse} for code in codes}
