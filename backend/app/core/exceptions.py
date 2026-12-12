"""Domain errors and their HTTP translation.

Services raise these; a single handler turns them into ``{"detail", "code"}``
JSON so routers never build error responses by hand.
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    status_code = 400
    code = "BAD_REQUEST"
    message = "The request could not be processed."
    headers: dict[str, str] | None = None

    def __init__(self, message: str | None = None):
        self.message = message or self.message
        super().__init__(self.message)


class EmailTakenError(AppError):
    status_code = 409
    code = "EMAIL_TAKEN"
    message = "This email is already registered."


class InvalidCredentialsError(AppError):
    status_code = 401
    code = "INVALID_CREDENTIALS"
    message = "Incorrect email or password."
    headers = {"WWW-Authenticate": "Bearer"}


class NotAuthenticatedError(AppError):
    status_code = 401
    code = "NOT_AUTHENTICATED"
    message = "Please log in to continue."
    headers = {"WWW-Authenticate": "Bearer"}


class ForbiddenError(AppError):
    status_code = 403
    code = "FORBIDDEN"
    message = "You do not have permission to do this."


def _error(status_code: int, detail: str, code: str, headers=None, **extra) -> JSONResponse:
    return JSONResponse({"detail": detail, "code": code, **extra}, status_code, headers=headers)


async def _handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
    return _error(exc.status_code, exc.message, exc.code, exc.headers)


async def _handle_validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    # Only field names and messages are returned: never echo submitted values (passwords).
    errors = [
        {"field": ".".join(str(p) for p in e["loc"] if p != "body") or "body", "message": e["msg"]}
        for e in exc.errors()
    ]
    summary = "; ".join(f"{e['field']}: {e['message']}" for e in errors)
    return _error(422, summary, "VALIDATION_ERROR", errors=errors)


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
