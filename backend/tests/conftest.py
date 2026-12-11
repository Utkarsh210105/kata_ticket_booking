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
