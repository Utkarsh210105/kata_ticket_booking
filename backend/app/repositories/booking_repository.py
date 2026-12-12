"""Database queries for bookings."""
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Booking


class BookingRepository:
    def __init__(self, session: Session):
        self._session = session

    def add(self, booking: Booking) -> None:
        self._session.add(booking)

    def list_for_user(self, user_id: int) -> list[Booking]:
        """The user's bookings, newest first, with their events loaded in the same query."""
        return list(
            self._session.scalars(
                select(Booking)
                .options(joinedload(Booking.event))
                .where(Booking.user_id == user_id)
                .order_by(Booking.booked_at.desc(), Booking.id.desc())
            )
        )
