"""Event management business rules."""
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    DuplicateEventCodeError,
    EventHasBookingsError,
    EventNotFoundError,
    SeatLimitError,
)
from app.models import Event
from app.repositories.event_repository import EventRepository, search_conditions
from app.schemas.event import MAX_SEATS, EventCreate, EventPage, EventUpdate
from app.schemas.search import EventSearchParams


class EventService:
    def __init__(self, session: Session):
        self._session = session
        self._events = EventRepository(session)

    def list_upcoming(self, limit: int, offset: int, filters: tuple = ()) -> EventPage:
        events, total = self._events.list_upcoming(
            datetime.now(timezone.utc), limit, offset, filters
        )
        return EventPage(items=events, total=total, limit=limit, offset=offset)

    def search(self, params: EventSearchParams) -> EventPage:
        """Upcoming events matching every filter that is set."""
        return self.list_upcoming(params.limit, params.offset, search_conditions(params))

    def get(self, event_id: int) -> Event:
        return self._require(self._events.get(event_id))

    def create(self, data: EventCreate) -> Event:
        self._ensure_code_is_free(data.event_code)
        event = Event(**data.model_dump())
        self._events.add(event)
        self._commit_unique_code(data.event_code)
        return event

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self._require(self._events.get_for_update(event_id))
        self._ensure_code_is_free(data.event_code, own_id=event.id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(event, field, value)
        self._commit_unique_code(data.event_code)
        self._session.refresh(event)
        return event

    def delete(self, event_id: int) -> None:
        """Refused while anyone holds a confirmed booking; cancelled ones are removed too."""
        event = self._require(self._events.get_for_update(event_id))
        if self._events.has_confirmed_bookings(event.id):
            raise EventHasBookingsError()
        self._events.delete_with_bookings(event)
        self._session.commit()

    def add_seats(self, event_id: int, seats: int) -> Event:
        # The row lock stops two concurrent additions (or bookings) losing an update.
        event = self._require(self._events.get_for_update(event_id))
        if event.seats_available + seats > MAX_SEATS:
            raise SeatLimitError()
        event.seats_available += seats
        self._session.commit()
        self._session.refresh(event)
        return event

    @staticmethod
    def _require(event: Event | None) -> Event:
        if event is None:
            raise EventNotFoundError()
        return event

    def _ensure_code_is_free(self, event_code: str, own_id: int | None = None) -> None:
        other = self._events.get_by_code(event_code)
        if other and other.id != own_id:
            raise DuplicateEventCodeError.for_code(event_code)

    def _commit_unique_code(self, event_code: str) -> None:
        try:
            self._session.commit()
        except IntegrityError as exc:  # another request took the code after our check
            self._session.rollback()
            raise DuplicateEventCodeError.for_code(event_code) from exc
