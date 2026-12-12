"""HTTP layer for /api/events."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_admin
from app.database import get_db
from app.routers.params import MAX_DB_INT, DbId
from app.schemas.event import AddSeatsRequest, EventCreate, EventOut, EventPage, EventUpdate
from app.schemas.search import EventSearchParams
from app.services.event_service import EventService

# Every event endpoint needs a logged-in user; writes additionally need an admin.
router = APIRouter(prefix="/api/events", tags=["events"], dependencies=[Depends(get_current_user)])
ADMIN_ONLY = [Depends(require_admin)]


def get_event_service(db: Session = Depends(get_db)) -> EventService:
    return EventService(db)


@router.get("", response_model=EventPage)
def list_events(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0, le=MAX_DB_INT),
    service: EventService = Depends(get_event_service),
):
    return service.list_upcoming(limit, offset)


# Declared before "/{event_id}" so that "search" is not read as an id.
@router.get("/search", response_model=EventPage)
def search_events(
    params: Annotated[EventSearchParams, Query()],
    service: EventService = Depends(get_event_service),
):
    return service.search(params)


@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: DbId, service: EventService = Depends(get_event_service)):
    return service.get(event_id)


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED, dependencies=ADMIN_ONLY)
def create_event(body: EventCreate, service: EventService = Depends(get_event_service)):
    return service.create(body)


@router.put("/{event_id}", response_model=EventOut, dependencies=ADMIN_ONLY)
def update_event(
    event_id: DbId, body: EventUpdate, service: EventService = Depends(get_event_service)
):
    return service.update(event_id, body)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=ADMIN_ONLY)
def delete_event(event_id: DbId, service: EventService = Depends(get_event_service)):
    service.delete(event_id)


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=ADMIN_ONLY)
def add_seats(
    event_id: DbId, body: AddSeatsRequest, service: EventService = Depends(get_event_service)
):
    return service.add_seats(event_id, body.seats)
