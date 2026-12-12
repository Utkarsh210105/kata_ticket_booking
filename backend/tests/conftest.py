"""Shared pytest fixtures. Tests run against a real PostgreSQL database (never in-memory)."""
import os
from pathlib import Path

import pytest
from dotenv import dotenv_values

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


@pytest.fixture(scope="session")
def test_database_url() -> str:
    """URL of the dedicated test database (TEST_DATABASE_URL from the env or the root .env)."""
    url = os.environ.get("TEST_DATABASE_URL") or dotenv_values(_ENV_FILE).get("TEST_DATABASE_URL")
    if not url:
        pytest.fail("TEST_DATABASE_URL is not set. Copy .env.example to .env and start Postgres.")
    return url


@pytest.fixture(scope="session")
def engine(test_database_url):
    """Engine for the test database with the schema created from the ORM metadata."""
    from app.database import Base, make_engine
    import app.models  # noqa: F401  (registers all tables on Base.metadata)

    engine = make_engine(test_database_url)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def db_session(engine):
    """A fresh session per test; all rows are truncated afterwards for isolation."""
    from sqlalchemy import text
    from sqlalchemy.orm import Session

    with Session(engine, expire_on_commit=False) as session:
        yield session
        session.rollback()
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE bookings, events, users RESTART IDENTITY CASCADE"))


TEST_JWT_SECRET = "test-only-secret-that-is-long-enough-for-hs256"


@pytest.fixture()
def app_settings(monkeypatch, test_database_url):
    """Point the application at the test database with a known JWT secret."""
    from app.config import get_settings

    monkeypatch.setenv("DATABASE_URL", test_database_url)
    monkeypatch.setenv("JWT_SECRET", TEST_JWT_SECRET)
    monkeypatch.setenv("JWT_EXPIRE_MINUTES", "30")
    get_settings.cache_clear()
    yield get_settings()
    get_settings.cache_clear()


@pytest.fixture()
def app(app_settings, engine, db_session):
    """A FastAPI app whose requests use the test database (one session per request)."""
    from app.database import get_db, make_session_factory
    from app.main import create_app

    factory = make_session_factory(engine)

    def override_get_db():
        with factory() as session:
            yield session

    application = create_app()
    application.dependency_overrides[get_db] = override_get_db
    return application


@pytest.fixture()
def client(app):
    from fastapi.testclient import TestClient

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def auth_headers(db_session, app_settings):
    """Factory: persist a user with the given role and return a Bearer header for them."""
    from app.core.security import create_access_token
    from app.models import User, UserRole

    def factory(role: str = "customer", email: str | None = None) -> dict[str, str]:
        user = User(
            name=role.title(),
            email=email or f"{role}@example.com",
            password_hash="unused",
            role=UserRole(role),
        )
        db_session.add(user)
        db_session.commit()
        return {"Authorization": f"Bearer {create_access_token(user.id, app_settings)}"}

    return factory


@pytest.fixture()
def admin_headers(auth_headers):
    return auth_headers("admin")


@pytest.fixture()
def customer_headers(auth_headers):
    return auth_headers("customer")


@pytest.fixture()
def make_event(db_session):
    """Factory: persist an event, defaulting to an upcoming concert."""
    from datetime import datetime, timedelta, timezone
    from decimal import Decimal

    from app.models import Event, EventCategory

    counter = iter(range(1, 1000))

    def factory(days_from_now: float = 7, **overrides):
        number = next(counter)
        values = dict(
            event_code=f"EVT-{number}",
            name=f"Event {number}",
            venue="City Arena",
            category=EventCategory.CONCERT,
            starts_at=datetime.now(timezone.utc) + timedelta(days=days_from_now),
            ticket_price=Decimal("50.00"),
            seats_available=100,
        )
        values.update(overrides)
        event = Event(**values)
        db_session.add(event)
        db_session.commit()
        return event

    return factory
