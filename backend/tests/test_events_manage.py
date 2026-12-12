"""Phase 4: create, list, read, update, delete events and add seats."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.models import Booking, BookingStatus, Event, User

URL = "/api/events"


def in_days(days: float) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def payload(**overrides):
    body = {
        "event_code": "rock-001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": in_days(10),
        "ticket_price": "49.99",
        "seats_available": 100,
    }
    body.update(overrides)
    return body


def count_events(db_session) -> int:
    return db_session.scalar(select(func.count(Event.id)))


def seats_of(db_session, event_id: int) -> int:
    db_session.expire_all()
    return db_session.get(Event, event_id).seats_available


def add_booking(db_session, event, status=BookingStatus.CONFIRMED):
    user = User(name="B", email=f"booker{event.id}-{status.value}@example.com", password_hash="x")
    booking = Booking(user=user, event=event, tickets=1, total_price=Decimal("50"), status=status)
    db_session.add(booking)
    db_session.commit()


class TestAccessControl:
    ADMIN_ONLY = [
        ("post", URL, payload()),
        ("put", f"{URL}/1", payload()),
        ("delete", f"{URL}/1", None),
        ("post", f"{URL}/1/add-seats", {"seats": 5}),
    ]

    @pytest.mark.parametrize("method,url,body", ADMIN_ONLY)
    def test_customers_cannot_use_admin_operations(
        self, client, customer_headers, make_event, db_session, method, url, body
    ):
        event = make_event()

        response = client.request(method, url, json=body, headers=customer_headers)

        assert response.status_code == 403
        assert response.json()["code"] == "FORBIDDEN"
        assert count_events(db_session) == 1
        assert seats_of(db_session, event.id) == 100

    @pytest.mark.parametrize(
        "method,url,body", ADMIN_ONLY + [("get", URL, None), ("get", f"{URL}/1", None)]
    )
    def test_anonymous_requests_are_unauthorized(self, client, method, url, body):
        assert client.request(method, url, json=body).status_code == 401


class TestCreate:
    def test_admin_creates_an_event(self, client, admin_headers):
        response = client.post(URL, json=payload(), headers=admin_headers)

        assert response.status_code == 201
        body = response.json()
        assert body["id"] > 0
        assert body["event_code"] == "ROCK-001"
        assert body["ticket_price"] == "49.99"
        assert body["seats_available"] == 100
        assert body["category"] == "concert"

    @pytest.mark.parametrize("code", ["rock-001", "ROCK-001", "  Rock-001 "])
    def test_duplicate_event_code_is_rejected(self, client, admin_headers, db_session, code):
        client.post(URL, json=payload(), headers=admin_headers)

        response = client.post(URL, json=payload(event_code=code), headers=admin_headers)

        assert response.status_code == 409
        assert response.json()["code"] == "DUPLICATE_EVENT_CODE"
        assert "ROCK-001" in response.json()["detail"]
        assert count_events(db_session) == 1

    @pytest.mark.parametrize(
        "overrides",
        [
            {"event_code": "   "},
            {"event_code": "x" * 51},
            {"name": ""},
            {"venue": ""},
            {"category": "opera"},
            {"starts_at": "tomorrow"},
            {"starts_at": "2030-01-01T10:00:00"},  # no timezone: ambiguous
            {"ticket_price": "-1"},
            {"ticket_price": "10.999"},
            {"ticket_price": "100000000.00"},
            {"seats_available": -1},
            {"seats_available": 2.5},
            {"seats_available": "10"},
            {"seats_available": 1_000_001},
        ],
    )
    def test_invalid_event_is_rejected(self, client, admin_headers, db_session, overrides):
        response = client.post(URL, json=payload(**overrides), headers=admin_headers)

        assert response.status_code == 422
        assert response.json()["code"] == "VALIDATION_ERROR"
        assert count_events(db_session) == 0


class TestListAndRead:
    def test_lists_only_upcoming_events_soonest_first(self, client, customer_headers, make_event):
        make_event(days_from_now=20, name="Later")
        make_event(days_from_now=-1, name="Past")
        make_event(days_from_now=2, name="Sooner")

        response = client.get(URL, headers=customer_headers)

        assert response.status_code == 200
        assert [e["name"] for e in response.json()["items"]] == ["Sooner", "Later"]
        assert response.json()["total"] == 2

    def test_paginates(self, client, customer_headers, make_event):
        for days in (1, 2, 3):
            make_event(days_from_now=days)

        body = client.get(f"{URL}?limit=2&offset=2", headers=customer_headers).json()

        assert body["total"] == 3
        assert len(body["items"]) == 1

    @pytest.mark.parametrize("query", ["limit=0", "limit=201", "offset=-1"])
    def test_rejects_bad_pagination(self, client, customer_headers, query):
        assert client.get(f"{URL}?{query}", headers=customer_headers).status_code == 422

    def test_reads_one_event(self, client, customer_headers, make_event):
        event = make_event(name="Solo")

        response = client.get(f"{URL}/{event.id}", headers=customer_headers)

        assert response.json()["name"] == "Solo"

    def test_unknown_event_is_404(self, client, customer_headers):
        response = client.get(f"{URL}/999", headers=customer_headers)

        assert response.status_code == 404
        assert response.json()["code"] == "EVENT_NOT_FOUND"


class TestUpdate:
    def test_admin_updates_details(self, client, admin_headers, make_event):
        event = make_event()

        response = client.put(
            f"{URL}/{event.id}",
            json=payload(name="Renamed", ticket_price="75.50", seats_available=40),
            headers=admin_headers,
        )

        assert response.status_code == 200
        assert response.json()["name"] == "Renamed"
        assert response.json()["ticket_price"] == "75.50"
        assert response.json()["seats_available"] == 40

    def test_omitting_seats_leaves_them_unchanged(self, client, admin_headers, make_event):
        """So editing a name cannot overwrite bookings made since the form was loaded."""
        event = make_event(seats_available=63)
        body = payload()
        del body["seats_available"]

        response = client.put(f"{URL}/{event.id}", json=body, headers=admin_headers)

        assert response.json()["seats_available"] == 63

    def test_keeping_its_own_code_is_allowed(self, client, admin_headers, make_event):
        event = make_event(event_code="KEEP-1")

        response = client.put(
            f"{URL}/{event.id}", json=payload(event_code="keep-1"), headers=admin_headers
        )

        assert response.status_code == 200

    def test_taking_another_events_code_is_rejected(
        self, client, admin_headers, make_event, db_session
    ):
        make_event(event_code="TAKEN-1")
        event = make_event(event_code="MINE-1")

        response = client.put(
            f"{URL}/{event.id}", json=payload(event_code="taken-1"), headers=admin_headers
        )

        assert response.status_code == 409
        assert response.json()["code"] == "DUPLICATE_EVENT_CODE"
        db_session.expire_all()
        assert db_session.get(Event, event.id).event_code == "MINE-1"

    def test_unknown_event_is_404(self, client, admin_headers):
        response = client.put(f"{URL}/999", json=payload(), headers=admin_headers)

        assert response.status_code == 404


class TestDelete:
    def test_admin_deletes_an_event(self, client, admin_headers, make_event, db_session):
        event = make_event()

        response = client.delete(f"{URL}/{event.id}", headers=admin_headers)

        assert response.status_code == 204
        assert count_events(db_session) == 0

    def test_refuses_while_confirmed_bookings_exist(
        self, client, admin_headers, make_event, db_session
    ):
        event = make_event()
        add_booking(db_session, event)

        response = client.delete(f"{URL}/{event.id}", headers=admin_headers)

        assert response.status_code == 409
        assert response.json()["code"] == "EVENT_HAS_BOOKINGS"
        assert count_events(db_session) == 1

    def test_removes_cancelled_bookings_with_the_event(
        self, client, admin_headers, make_event, db_session
    ):
        event = make_event()
        add_booking(db_session, event, BookingStatus.CANCELLED)

        response = client.delete(f"{URL}/{event.id}", headers=admin_headers)

        assert response.status_code == 204
        assert db_session.scalar(select(func.count(Booking.id))) == 0

    def test_unknown_event_is_404(self, client, admin_headers):
        assert client.delete(f"{URL}/999", headers=admin_headers).status_code == 404


class TestAddSeats:
    def test_admin_adds_seats(self, client, admin_headers, make_event):
        event = make_event(seats_available=0)

        response = client.post(
            f"{URL}/{event.id}/add-seats", json={"seats": 50}, headers=admin_headers
        )

        assert response.status_code == 200
        assert response.json()["seats_available"] == 50

    @pytest.mark.parametrize("seats", [0, -5, 1.5, "10", None, 1_000_001])
    def test_invalid_amounts_are_rejected(
        self, client, admin_headers, make_event, db_session, seats
    ):
        event = make_event()

        response = client.post(
            f"{URL}/{event.id}/add-seats", json={"seats": seats}, headers=admin_headers
        )

        assert response.status_code == 422
        assert seats_of(db_session, event.id) == 100

    def test_total_cannot_exceed_the_maximum(self, client, admin_headers, make_event, db_session):
        event = make_event(seats_available=999_999)

        response = client.post(
            f"{URL}/{event.id}/add-seats", json={"seats": 2}, headers=admin_headers
        )

        assert response.status_code == 409
        assert response.json()["code"] == "SEAT_LIMIT_EXCEEDED"
        assert seats_of(db_session, event.id) == 999_999

    def test_concurrent_additions_are_not_lost(
        self, client, admin_headers, make_event, db_session
    ):
        event = make_event(seats_available=0)

        def add(_):
            return client.post(
                f"{URL}/{event.id}/add-seats", json={"seats": 1}, headers=admin_headers
            ).status_code

        with ThreadPoolExecutor(max_workers=10) as pool:
            statuses = list(pool.map(add, range(20)))

        assert statuses == [200] * 20
        assert seats_of(db_session, event.id) == 20

    def test_unknown_event_is_404(self, client, admin_headers):
        response = client.post(f"{URL}/999/add-seats", json={"seats": 1}, headers=admin_headers)

        assert response.status_code == 404
