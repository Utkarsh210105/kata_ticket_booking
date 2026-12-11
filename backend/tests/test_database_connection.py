"""Phase 1: the app must be configurable from the environment and reach PostgreSQL."""
from sqlalchemy import text

from app.config import Settings
from app.database import make_engine


def test_settings_read_values_from_environment(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@localhost:5432/x")
    monkeypatch.setenv("JWT_SECRET", "unit-test-secret")
    monkeypatch.setenv("JWT_EXPIRE_MINUTES", "15")

    settings = Settings(_env_file=None)

    assert settings.database_url.endswith("/x")
    assert settings.jwt_secret == "unit-test-secret"
    assert settings.jwt_expire_minutes == 15


def test_engine_connects_to_postgresql(test_database_url):
    engine = make_engine(test_database_url)

    with engine.connect() as connection:
        assert connection.execute(text("SELECT 1")).scalar() == 1
        assert connection.dialect.name == "postgresql"
