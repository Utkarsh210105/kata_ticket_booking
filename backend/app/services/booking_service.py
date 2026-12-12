"""Booking business rules."""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.exceptions import (
    AlreadyCancelledError,
    BookingNotFoundError,
    EventNotFoundError,
    EventStartedError,
    ForbiddenError,
    SeatsUnavailableError,
)
from app.models import Booking, BookingStatus, User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository


class BookingService:
    def __init__(self, session: Session):
        self._session = session
        self._bookings = BookingRepository(session)
        self._events = EventRepository(session)

    def book(self, user: User, event_id: int, tickets: int) -> Booking:
        """Take seats and record the booking in one transaction.

        The event row stays locked until commit, so concurrent requests queue up and each
        sees the seat count left by the previous one: overselling is impossible.
        """
        event = self._events.get_for_update(event_id)
        if event is None:
            raise EventNotFoundError()
        if event.has_started():
            raise EventStartedError()
        if tickets > event.seats_available:
            raise SeatsUnavailableError.remaining(event.seats_available)

        event.seats_available -= tickets
        booking = Booking(
            user_id=user.id,
            event=event,
            tickets=tickets,
            total_price=event.ticket_price * tickets,
        )
        self._bookings.add(booking)
        self._session.commit()
        self._session.refresh(booking)
        return booking

    def cancel(self, user: User, booking_id: int) -> Booking:
        """Mark the owner's booking cancelled and return its seats, in one transaction."""
        booking = self._bookings.get(booking_id)
        if booking is None:
            raise BookingNotFoundError()
        if booking.user_id != user.id:
            raise ForbiddenError("You can only cancel your own bookings.")

        # Lock order is always event, then booking (same as booking), to avoid deadlocks.
        event = self._events.get_for_update(booking.event_id)
        booking = self._bookings.get_for_update(booking_id)
        if booking is None:  # the event was deleted while we waited for the lock
            raise BookingNotFoundError()
        if booking.status == BookingStatus.CANCELLED:
            raise AlreadyCancelledError()
        if event.has_started():
            raise EventStartedError()

        booking.status = BookingStatus.CANCELLED
        booking.cancelled_at = datetime.now(timezone.utc)
        event.seats_available += booking.tickets
        self._session.commit()
        return booking

    def list_for_user(self, user: User) -> list[Booking]:
        return self._bookings.list_for_user(user.id)
