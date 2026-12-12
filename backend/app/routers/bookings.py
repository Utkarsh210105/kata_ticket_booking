"""HTTP layer for booking tickets and viewing bookings."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database import get_db
from app.models import User
from app.routers.params import DbId
from app.schemas.booking import BookingOut, BookRequest
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api", tags=["bookings"])


def get_booking_service(db: Session = Depends(get_db)) -> BookingService:
    return BookingService(db)


@router.post(
    "/events/{event_id}/book", response_model=BookingOut, status_code=status.HTTP_201_CREATED
)
def book_tickets(
    event_id: DbId,
    body: BookRequest,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    return service.book(user, event_id, body.tickets)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: DbId,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    return service.cancel(user, booking_id)


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    return service.list_for_user(user)
