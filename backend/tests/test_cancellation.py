"""Phase 5: cancelling bookings."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.models import Booking, BookingStatus, Event


def cancel_url(booking_id: int) -> str:
    return f"/api/bookings/{booking_id}/cancel"


def seats_of(db_session, event_id: int) -> int:
    db_session.expire_all()
    return db_session.get(Event, event_id).seats_available


def status_of(db_session, booking_id: int) -> BookingStatus:
    db_session.expire_all()
    return db_session.get(Booking, booking_id).status


@pytest.fixture()
def booked(client, customer_headers, make_event):
    """A customer's confirmed booking of 3 tickets on an event with 10 seats."""
    event = make_event(seats_available=10)
    response = client.post(
        f"/api/events/{event.id}/book", json={"tickets": 3}, headers=customer_headers
    )
    return event.id, response.json()["id"]


def start_event(db_session, event_id: int) -> None:
    db_session.get(Event, event_id).starts_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    db_session.commit()


class TestCancel:
    def test_owner_cancels_and_seats_are_restored(
        self, client, customer_headers, booked, db_session
    ):
        event_id, booking_id = booked

        response = client.post(cancel_url(booking_id), headers=customer_headers)

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "cancelled"
        assert body["cancelled_at"] is not None
        assert body["can_cancel"] is False
        assert body["tickets"] == 3
        assert seats_of(db_session, event_id) == 10

    def test_record_is_kept_in_history(self, client, customer_headers, booked):
        _, booking_id = booked
        client.post(cancel_url(booking_id), headers=customer_headers)

        history = client.get("/api/bookings/me", headers=customer_headers).json()

        assert [(b["id"], b["status"]) for b in history] == [(booking_id, "cancelled")]

    def test_cannot_cancel_twice(self, client, customer_headers, booked, db_session):
        event_id, booking_id = booked
        client.post(cancel_url(booking_id), headers=customer_headers)

        response = client.post(cancel_url(booking_id), headers=customer_headers)

        assert response.status_code == 409
        assert response.json()["code"] == "ALREADY_CANCELLED"
        assert seats_of(db_session, event_id) == 10

    @pytest.mark.parametrize("role", ["customer", "admin"])
    def test_nobody_else_can_cancel(self, client, auth_headers, booked, db_session, role):
        """Not even an admin: only the user who made the booking."""
        event_id, booking_id = booked
        intruder = auth_headers(role, email="intruder@example.com")

        response = client.post(cancel_url(booking_id), headers=intruder)

        assert response.status_code == 403
        assert response.json()["code"] == "FORBIDDEN"
        assert status_of(db_session, booking_id) == BookingStatus.CONFIRMED
        assert seats_of(db_session, event_id) == 7

    def test_cannot_cancel_after_the_event_starts(
        self, client, customer_headers, booked, db_session
    ):
        event_id, booking_id = booked
        start_event(db_session, event_id)

        response = client.post(cancel_url(booking_id), headers=customer_headers)

        assert response.status_code == 409
        assert response.json()["code"] == "EVENT_STARTED"
        assert status_of(db_session, booking_id) == BookingStatus.CONFIRMED
        assert seats_of(db_session, event_id) == 7

    def test_history_marks_started_events_as_not_cancellable(
        self, client, customer_headers, booked, db_session
    ):
        event_id, _ = booked
        start_event(db_session, event_id)

        history = client.get("/api/bookings/me", headers=customer_headers).json()

        assert history[0]["can_cancel"] is False

    def test_unknown_booking_is_404(self, client, customer_headers):
        response = client.post(cancel_url(999), headers=customer_headers)

        assert response.status_code == 404
        assert response.json()["code"] == "BOOKING_NOT_FOUND"

    def test_requires_login(self, client, booked, db_session):
        event_id, booking_id = booked

        assert client.post(cancel_url(booking_id)).status_code == 401
        assert seats_of(db_session, event_id) == 7

    def test_simultaneous_cancellations_restore_seats_once(
        self, client, customer_headers, booked, db_session
    ):
        event_id, booking_id = booked

        def cancel(_):
            return client.post(cancel_url(booking_id), headers=customer_headers).status_code

        with ThreadPoolExecutor(max_workers=10) as pool:
            statuses = list(pool.map(cancel, range(10)))

        assert statuses.count(200) == 1
        assert statuses.count(409) == 9
        assert seats_of(db_session, event_id) == 10

    def test_freed_seats_can_be_booked_again(self, client, customer_headers, booked, db_session):
        event_id, booking_id = booked
        client.post(cancel_url(booking_id), headers=customer_headers)

        response = client.post(
            f"/api/events/{event_id}/book", json={"tickets": 10}, headers=customer_headers
        )

        assert response.status_code == 201
        assert seats_of(db_session, event_id) == 0
        statuses = db_session.scalars(select(Booking.status).order_by(Booking.id)).all()
        assert statuses == [BookingStatus.CANCELLED, BookingStatus.CONFIRMED]
