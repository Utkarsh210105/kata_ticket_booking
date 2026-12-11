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
