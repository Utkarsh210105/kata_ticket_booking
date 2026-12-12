"""The seed script is the only way to create an admin account."""
import pytest
from pydantic import ValidationError
from sqlalchemy import func, select

from app.core.security import verify_password
from app.models import Event, EventCategory, User, UserRole
from scripts.seed import seed_admin, seed_demo_events


def test_creates_an_admin_with_a_hashed_password(db_session):
    created = seed_admin(db_session, "Admin@Example.com", "admin-pass-123")

    admin = db_session.scalar(select(User))
    assert created is True
    assert admin.role == UserRole.ADMIN
    assert admin.email == "admin@example.com"
    assert verify_password("admin-pass-123", admin.password_hash)


def test_running_twice_does_not_duplicate_or_change_the_account(db_session):
    seed_admin(db_session, "admin@example.com", "admin-pass-123")

    created = seed_admin(db_session, "ADMIN@example.com", "another-pass-456")

    assert created is False
    assert db_session.scalar(select(func.count(User.id))) == 1
    assert verify_password("admin-pass-123", db_session.scalar(select(User)).password_hash)


def test_refuses_to_promote_an_existing_customer(db_session):
    db_session.add(User(name="C", email="c@example.com", password_hash="x"))
    db_session.commit()

    with pytest.raises(ValueError, match="not an admin"):
        seed_admin(db_session, "c@example.com", "admin-pass-123")

    assert db_session.scalar(select(User)).role == UserRole.CUSTOMER


def test_rejects_a_weak_password(db_session):
    with pytest.raises(ValidationError):
        seed_admin(db_session, "admin@example.com", "short")

    assert db_session.scalar(select(User)) is None


def test_demo_events_are_upcoming_varied_and_not_duplicated(db_session):
    first_run = seed_demo_events(db_session)
    second_run = seed_demo_events(db_session)

    events = db_session.scalars(select(Event)).all()
    assert first_run == len(events) >= 8
    assert second_run == 0
    assert all(not event.has_started() for event in events)
    assert {event.category for event in events} >= {
        EventCategory.CONCERT, EventCategory.CONFERENCE,
        EventCategory.SPORTS, EventCategory.THEATRE,
    }
    assert any(event.seats_available == 0 for event in events)  # shows the sold-out state
