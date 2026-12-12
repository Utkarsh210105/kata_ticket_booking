"""Request/response models for events."""
from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
)

from app.models import EventCategory
from app.models.event import MAX_SEATS


def _text(max_length: int):
    return Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=max_length)]


# strict=True rejects 2.5, "10" and true: seat counts must be whole numbers.
SeatCount = Annotated[int, Field(strict=True, ge=0, le=MAX_SEATS)]
Price = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]


_EARLIEST_START = datetime(1970, 1, 1, tzinfo=timezone.utc)
_LATEST_START = datetime(9999, 1, 1, tzinfo=timezone.utc)


def _within_calendar(value: datetime) -> datetime:
    """Keep dates well inside what both Python and PostgreSQL can represent."""
    if not _EARLIEST_START <= value <= _LATEST_START:
        raise ValueError("must be between the years 1970 and 9998")
    return value


EventStart = Annotated[AwareDatetime, AfterValidator(_within_calendar)]


class _EventDetails(BaseModel):
    event_code: _text(50)
    name: _text(200)
    venue: _text(200)
    category: EventCategory
    starts_at: EventStart
    ticket_price: Price


class EventCreate(_EventDetails):
    seats_available: SeatCount


class EventUpdate(_EventDetails):
    # Omit to leave seats untouched, so an edit cannot overwrite concurrent bookings.
    seats_available: SeatCount | None = None


class AddSeatsRequest(BaseModel):
    seats: Annotated[int, Field(strict=True, ge=1, le=MAX_SEATS)]


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: EventCategory
    starts_at: AwareDatetime
    ticket_price: Decimal
    seats_available: int


class EventPage(BaseModel):
    items: list[EventOut]
    total: int
    limit: int
    offset: int
