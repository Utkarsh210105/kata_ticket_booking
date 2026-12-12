"""Request/response models for bookings."""
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.models import BookingStatus
from app.schemas.event import MAX_SEATS, EventOut


class BookRequest(BaseModel):
    # strict=True rejects 1.5, 2.0, "2" and true: tickets must be a whole number.
    tickets: Annotated[int, Field(strict=True, ge=1, le=MAX_SEATS)]


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tickets: int
    total_price: Decimal
    status: BookingStatus
    booked_at: datetime
    cancelled_at: datetime | None
    can_cancel: bool
    event: EventOut
