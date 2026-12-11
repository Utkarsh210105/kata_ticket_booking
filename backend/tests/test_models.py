"""Phase 2: database models, relationships and constraints (run against PostgreSQL)."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Booking, BookingStatus, Event, EventCategory, User, UserRole


def make_user(email: str = "alice@example.com", **overrides) -> User:
    return User(name="Alice", email=email, password_hash="hashed", **overrides)


def make_event(code: str = "ROCK-001", **overrides) -> Event:
    values = dict(
        event_code=code,
        name="Rock Night",
        venue="City Arena",
        category=EventCategory.CONCERT,
        starts_at=datetime.now(timezone.utc) + timedelta(days=7),
        ticket_price=Decimal("49.99"),
        seats_available=100,
    )
    values.update(overrides)
    return Event(**values)


def persist(session, *objects):
    session.add_all(objects)
    session.commit()


class TestUser:
    def test_defaults_to_customer_role_and_sets_created_at(self, db_session):
        user = make_user()
        persist(db_session, user)

        assert user.id is not None
        assert user.role == UserRole.CUSTOMER
        assert user.created_at is not None

    def test_can_be_created_as_admin(self, db_session):
        user = make_user(role=UserRole.ADMIN)
        persist(db_session, user)

        assert user.role == UserRole.ADMIN

    def test_email_is_unique(self, db_session):
        persist(db_session, make_user("dup@example.com"))

        with pytest.raises(IntegrityError):
            persist(db_session, make_user("dup@example.com"))

    def test_email_uniqueness_ignores_case(self, db_session):
        persist(db_session, make_user("Bob@Example.com"))

        with pytest.raises(IntegrityError):
            persist(db_session, make_user("bob@example.com"))


class TestEvent:
    def test_persists_all_required_fields(self, db_session):
        event = make_event()
        persist(db_session, event)

        assert event.id is not None
        assert event.ticket_price == Decimal("49.99")
        assert event.category == EventCategory.CONCERT
        assert event.starts_at.tzinfo is not None

    def test_event_code_is_normalised_to_upper_case(self, db_session):
        event = make_event("  rock-002 ")
        persist(db_session, event)

        assert event.event_code == "ROCK-002"

    def test_event_code_is_unique(self, db_session):
        persist(db_session, make_event("DUP-1"))

        with pytest.raises(IntegrityError):
            persist(db_session, make_event("DUP-1"))

    def test_event_code_uniqueness_ignores_case(self, db_session):
        persist(db_session, make_event("abc-1"))

        with pytest.raises(IntegrityError):
            persist(db_session, make_event("ABC-1"))

    def test_seats_available_cannot_be_negative(self, db_session):
        with pytest.raises(IntegrityError):
            persist(db_session, make_event(seats_available=-1))

    def test_ticket_price_cannot_be_negative(self, db_session):
        with pytest.raises(IntegrityError):
            persist(db_session, make_event(ticket_price=Decimal("-0.01")))

    def test_zero_seats_is_allowed_for_sold_out_events(self, db_session):
        event = make_event(seats_available=0)
        persist(db_session, event)

        assert event.seats_available == 0


class TestBooking:
    def _booking(self, user, event, **overrides) -> Booking:
        values = dict(user=user, event=event, tickets=2, total_price=Decimal("99.98"))
        values.update(overrides)
        return Booking(**values)

    def test_defaults_to_confirmed_and_records_booking_time(self, db_session):
        user, event = make_user(), make_event()
        booking = self._booking(user, event)
        persist(db_session, user, event, booking)

        assert booking.status == BookingStatus.CONFIRMED
        assert booking.booked_at is not None
        assert booking.cancelled_at is None
        assert booking.total_price == Decimal("99.98")

    def test_links_user_and_event_both_ways(self, db_session):
        user, event = make_user(), make_event()
        booking = self._booking(user, event)
        persist(db_session, user, event, booking)

        assert booking.user_id == user.id
        assert booking.event_id == event.id
        assert user.bookings == [booking]
        assert event.bookings == [booking]

    @pytest.mark.parametrize("tickets", [0, -3])
    def test_tickets_must_be_at_least_one(self, db_session, tickets):
        user, event = make_user(), make_event()

        with pytest.raises(IntegrityError):
            persist(db_session, user, event, self._booking(user, event, tickets=tickets))

    def test_booking_requires_existing_user_and_event(self, db_session):
        orphan = Booking(user_id=999, event_id=999, tickets=1, total_price=Decimal("10"))

        with pytest.raises(IntegrityError):
            persist(db_session, orphan)

    def test_event_with_bookings_cannot_be_deleted_directly(self, db_session):
        user, event = make_user(), make_event()
        persist(db_session, user, event, self._booking(user, event))

        db_session.delete(event)
        with pytest.raises(IntegrityError):
            db_session.commit()
