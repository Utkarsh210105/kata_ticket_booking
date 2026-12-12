"""Phase 5: booking tickets and viewing your own bookings."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.models import Booking, BookingStatus, Event, User

MY_BOOKINGS = "/api/bookings/me"


def book_url(event_id: int) -> str:
    return f"/api/events/{event_id}/book"


def seats_of(db_session, event_id: int) -> int:
    db_session.expire_all()
    return db_session.get(Event, event_id).seats_available


def booking_count(db_session) -> int:
    return db_session.scalar(select(func.count(Booking.id)))


class TestBookTickets:
    def test_successful_booking_is_recorded_and_takes_seats(
        self, client, customer_headers, make_event, db_session
    ):
        event = make_event(ticket_price=Decimal("49.99"), seats_available=10)

        response = client.post(book_url(event.id), json={"tickets": 2}, headers=customer_headers)

        assert response.status_code == 201
        body = response.json()
        assert body["tickets"] == 2
        assert body["total_price"] == "99.98"
        assert body["status"] == "confirmed"
        assert body["booked_at"] is not None
        assert body["cancelled_at"] is None
        assert body["can_cancel"] is True
        assert body["event"]["id"] == event.id
        assert seats_of(db_session, event.id) == 8
        booking = db_session.scalar(select(Booking))
        user = db_session.scalar(select(User).where(User.email == "customer@example.com"))
        assert (booking.user_id, booking.event_id) == (user.id, event.id)

    def test_can_book_the_last_seats(self, client, customer_headers, make_event, db_session):
        event = make_event(seats_available=3)

        response = client.post(book_url(event.id), json={"tickets": 3}, headers=customer_headers)

        assert response.status_code == 201
        assert seats_of(db_session, event.id) == 0

    def test_later_price_changes_do_not_alter_the_total(
        self, client, customer_headers, make_event, db_session
    ):
        event = make_event(ticket_price=Decimal("10.00"))
        client.post(book_url(event.id), json={"tickets": 3}, headers=customer_headers)

        db_session.get(Event, event.id).ticket_price = Decimal("99.00")
        db_session.commit()

        booking = client.get(MY_BOOKINGS, headers=customer_headers).json()[0]
        assert booking["total_price"] == "30.00"

    def test_very_large_totals_are_stored(self, client, customer_headers, make_event):
        """The highest allowed price times several tickets must not overflow."""
        event = make_event(ticket_price=Decimal("99999999.99"))

        response = client.post(book_url(event.id), json={"tickets": 5}, headers=customer_headers)

        assert response.status_code == 201
        assert response.json()["total_price"] == "499999999.95"

    @pytest.mark.parametrize("tickets", [0, -1, 1.5, 2.0, "2", True, None])
    def test_ticket_count_must_be_a_whole_number_of_at_least_one(
        self, client, customer_headers, make_event, db_session, tickets
    ):
        event = make_event()

        response = client.post(
            book_url(event.id), json={"tickets": tickets}, headers=customer_headers
        )

        assert response.status_code == 422
        assert response.json()["code"] == "VALIDATION_ERROR"
        assert seats_of(db_session, event.id) == 100
        assert booking_count(db_session) == 0

    @pytest.mark.parametrize("available,requested", [(3, 4), (0, 1)])
    def test_cannot_book_more_than_available(
        self, client, customer_headers, make_event, db_session, available, requested
    ):
        event = make_event(seats_available=available)

        response = client.post(
            book_url(event.id), json={"tickets": requested}, headers=customer_headers
        )

        assert response.status_code == 409
        assert response.json()["code"] == "SEATS_UNAVAILABLE"
        assert str(available) in response.json()["detail"]
        assert seats_of(db_session, event.id) == available
        assert booking_count(db_session) == 0

    def test_cannot_book_an_event_that_has_started(
        self, client, customer_headers, make_event, db_session
    ):
        event = make_event(days_from_now=-0.01)

        response = client.post(book_url(event.id), json={"tickets": 1}, headers=customer_headers)

        assert response.status_code == 409
        assert response.json()["code"] == "EVENT_STARTED"
        assert seats_of(db_session, event.id) == 100
        assert booking_count(db_session) == 0

    def test_unknown_event_is_404(self, client, customer_headers):
        response = client.post(book_url(999), json={"tickets": 1}, headers=customer_headers)

        assert response.status_code == 404
        assert response.json()["code"] == "EVENT_NOT_FOUND"

    def test_requires_login(self, client, make_event, db_session):
        event = make_event()

        assert client.post(book_url(event.id), json={"tickets": 1}).status_code == 401
        assert seats_of(db_session, event.id) == 100


class TestConcurrentBooking:
    @pytest.mark.parametrize("tickets,expected_successes", [(1, 5), (2, 2)])
    def test_simultaneous_requests_never_oversell(
        self, client, customer_headers, make_event, db_session, tickets, expected_successes
    ):
        event = make_event(seats_available=5)

        def book(_):
            return client.post(
                book_url(event.id), json={"tickets": tickets}, headers=customer_headers
            ).status_code

        with ThreadPoolExecutor(max_workers=20) as pool:
            statuses = list(pool.map(book, range(20)))

        assert statuses.count(201) == expected_successes
        assert statuses.count(409) == 20 - expected_successes
        assert booking_count(db_session) == expected_successes
        sold = db_session.scalar(
            select(func.sum(Booking.tickets)).where(Booking.status == BookingStatus.CONFIRMED)
        )
        assert sold + seats_of(db_session, event.id) == 5


class TestMyBookings:
    def test_lists_only_my_bookings_newest_first(
        self, client, customer_headers, auth_headers, make_event
    ):
        first, second, other = make_event(name="First"), make_event(name="Second"), make_event()
        someone_else = auth_headers("customer", email="other@example.com")
        client.post(book_url(first.id), json={"tickets": 1}, headers=customer_headers)
        client.post(book_url(second.id), json={"tickets": 1}, headers=customer_headers)
        client.post(book_url(other.id), json={"tickets": 1}, headers=someone_else)

        response = client.get(MY_BOOKINGS, headers=customer_headers)

        assert response.status_code == 200
        assert [b["event"]["name"] for b in response.json()] == ["Second", "First"]

    def test_is_empty_for_a_new_user(self, client, customer_headers):
        assert client.get(MY_BOOKINGS, headers=customer_headers).json() == []

    def test_requires_login(self, client):
        assert client.get(MY_BOOKINGS).status_code == 401
