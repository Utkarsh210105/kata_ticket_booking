"""Database queries for events."""
from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.exceptions import EventNotFoundError
from app.models import Booking, BookingStatus, Event
from app.schemas.search import EventSearchParams


def search_conditions(params: EventSearchParams) -> tuple:
    """SQL conditions for the filters that are set."""
    conditions = []
    # autoescape makes "%" and "_" in user input match literally.
    if params.q:
        conditions.append(Event.name.icontains(params.q, autoescape=True))
    if params.venue:
        conditions.append(Event.venue.icontains(params.venue, autoescape=True))
    if params.category:
        conditions.append(Event.category == params.category)
    if params.date_from:
        conditions.append(Event.starts_at >= params.date_from)
    if params.date_to:
        conditions.append(Event.starts_at <= params.date_to)
    if params.min_price is not None:
        conditions.append(Event.ticket_price >= params.min_price)
    if params.max_price is not None:
        conditions.append(Event.ticket_price <= params.max_price)
    return tuple(conditions)


class EventRepository:
    def __init__(self, session: Session):
        self._session = session

    def get(self, event_id: int) -> Event | None:
        return self._session.get(Event, event_id)

    def get_for_update(self, event_id: int) -> Event | None:
        """Load and row-lock the event until the transaction ends."""
        return self._session.scalar(
            select(Event)
            .where(Event.id == event_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

    def lock(self, event_id: int) -> Event:
        """Row-lock an event that must exist, ready to be changed."""
        event = self.get_for_update(event_id)
        if event is None:
            raise EventNotFoundError()
        return event

    def get_by_code(self, event_code: str) -> Event | None:
        return self._session.scalar(
            select(Event).where(Event.event_code == event_code.strip().upper())
        )

    def list_upcoming(
        self, now: datetime, limit: int, offset: int, filters: tuple = ()
    ) -> tuple[list[Event], int]:
        """One page of events starting after ``now`` (soonest first) and the total count."""
        conditions = (Event.starts_at > now, *filters)
        total = self._session.scalar(select(func.count(Event.id)).where(*conditions))
        events = self._session.scalars(
            select(Event)
            .where(*conditions)
            .order_by(Event.starts_at, Event.id)
            .limit(limit)
            .offset(offset)
        )
        return list(events), total

    def has_confirmed_bookings(self, event_id: int) -> bool:
        return (
            self._session.scalar(
                select(Booking.id)
                .where(Booking.event_id == event_id, Booking.status == BookingStatus.CONFIRMED)
                .limit(1)
            )
            is not None
        )

    def add(self, event: Event) -> None:
        self._session.add(event)

    def delete_with_bookings(self, event: Event) -> None:
        self._session.execute(delete(Booking).where(Booking.event_id == event.id))
        self._session.delete(event)
