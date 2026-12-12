"""Database queries for bookings."""
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Booking


class BookingRepository:
    def __init__(self, session: Session):
        self._session = session

    def get(self, booking_id: int) -> Booking | None:
        return self._session.get(Booking, booking_id)

    def get_for_update(self, booking_id: int) -> Booking | None:
        """Re-read and row-lock the booking, discarding any cached state."""
        return self._session.scalar(
            select(Booking)
            .where(Booking.id == booking_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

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
