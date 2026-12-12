"""Booking business rules."""
from sqlalchemy.orm import Session

from app.core.exceptions import EventNotFoundError, EventStartedError, SeatsUnavailableError
from app.models import Booking, User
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

    def list_for_user(self, user: User) -> list[Booking]:
        return self._bookings.list_for_user(user.id)
