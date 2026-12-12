"""Domain errors and their HTTP translation.

Services raise these; a single handler turns them into ``{"detail", "code"}``
JSON so routers never build error responses by hand.
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError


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


class EventNotFoundError(AppError):
    status_code = 404
    code = "EVENT_NOT_FOUND"
    message = "Event not found."


class DuplicateEventCodeError(AppError):
    status_code = 409
    code = "DUPLICATE_EVENT_CODE"

    @classmethod
    def for_code(cls, event_code: str) -> "DuplicateEventCodeError":
        return cls(f"An event with code {event_code.strip().upper()} already exists.")


class EventHasBookingsError(AppError):
    status_code = 409
    code = "EVENT_HAS_BOOKINGS"
    message = "This event has confirmed bookings and cannot be deleted."


class SeatLimitError(AppError):
    status_code = 409
    code = "SEAT_LIMIT_EXCEEDED"
    message = "That would exceed the maximum number of seats for an event."


class EventStartedError(AppError):
    status_code = 409
    code = "EVENT_STARTED"
    message = "This event has already started."


class SeatsUnavailableError(AppError):
    status_code = 409
    code = "SEATS_UNAVAILABLE"

    @classmethod
    def remaining(cls, seats: int) -> "SeatsUnavailableError":
        return cls(f"Not enough seats: only {seats} left for this event.")


class BookingNotFoundError(AppError):
    status_code = 404
    code = "BOOKING_NOT_FOUND"
    message = "Booking not found."


class AlreadyCancelledError(AppError):
    status_code = 409
    code = "ALREADY_CANCELLED"
    message = "This booking has already been cancelled."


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


async def _handle_data_error(_request: Request, _exc: DataError) -> JSONResponse:
    # The database refused a value (for example a NUL character). Its message is not echoed.
    return _error(422, "A value in the request is not allowed.", "INVALID_VALUE")


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(DataError, _handle_data_error)
