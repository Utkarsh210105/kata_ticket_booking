"""The seed script is the only way to create an admin account."""
import pytest
from pydantic import ValidationError
from sqlalchemy import func, select

from app.core.security import verify_password
from app.models import User, UserRole
from scripts.seed import seed_admin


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
