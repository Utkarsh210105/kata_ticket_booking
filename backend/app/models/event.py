"""Event model."""
import enum
from datetime import datetime, timezone
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.core.exceptions import SeatLimitError, SeatsUnavailableError
from app.database import Base
from app.models._types import enum_type

if TYPE_CHECKING:
    from app.models.booking import Booking


MAX_SEATS = 1_000_000


class EventCategory(str, enum.Enum):
    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"
    OTHER = "other"


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("seats_available >= 0", name="ck_events_seats_non_negative"),
        CheckConstraint("ticket_price >= 0", name="ck_events_price_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    event_code: Mapped[str] = mapped_column(String(50), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    venue: Mapped[str] = mapped_column(String(200), index=True)
    category: Mapped[EventCategory] = mapped_column(
        enum_type(EventCategory, "event_category"),
        index=True,
    )
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    ticket_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    seats_available: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    bookings: Mapped[list["Booking"]] = relationship(back_populates="event")

    def has_started(self) -> bool:
        return self.starts_at <= datetime.now(timezone.utc)

    # The three seat changes below assume the caller holds the row lock on this event.

    def take_seats(self, count: int) -> None:
        if count > self.seats_available:
            raise SeatsUnavailableError.remaining(self.seats_available)
        self.seats_available -= count

    def return_seats(self, count: int) -> None:
        """Give back the seats of a cancelled booking."""
        self.seats_available += count

    def add_seats(self, count: int) -> None:
        """Increase capacity, up to the limit for one event."""
        if self.seats_available + count > MAX_SEATS:
            raise SeatLimitError()
        self.seats_available += count

    @validates("event_code")
    def _normalise_event_code(self, _key: str, value: str) -> str:
        """Codes are stored trimmed and upper-case so uniqueness is case-insensitive."""
        return value.strip().upper()
