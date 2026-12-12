"""Regression: the Alembic migrations build the same schema as the models, both ways."""
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

_BACKEND = Path(__file__).resolve().parents[1]
_SCRATCH_DB = "ticketing_migration_check"


@pytest.fixture()
def scratch_database_url(test_database_url, monkeypatch):
    """An empty throwaway database, dropped afterwards."""
    from app.config import get_settings

    admin = create_engine(test_database_url, isolation_level="AUTOCOMMIT")
    with admin.connect() as connection:
        connection.execute(text(f"DROP DATABASE IF EXISTS {_SCRATCH_DB} WITH (FORCE)"))
        connection.execute(text(f"CREATE DATABASE {_SCRATCH_DB}"))
    url = make_url(test_database_url).set(database=_SCRATCH_DB).render_as_string(hide_password=False)
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("JWT_SECRET", "unused-by-migrations-but-required-by-settings")
    get_settings.cache_clear()
    yield url
    get_settings.cache_clear()
    with admin.connect() as connection:
        connection.execute(text(f"DROP DATABASE {_SCRATCH_DB} WITH (FORCE)"))
    admin.dispose()


def test_migrations_upgrade_match_models_and_downgrade_cleanly(scratch_database_url):
    config = Config(str(_BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(_BACKEND / "alembic"))

    command.upgrade(config, "head")
    command.check(config)  # raises if the models have changes no migration covers
    command.downgrade(config, "base")
    command.upgrade(config, "head")  # fails if downgrade left types behind

    engine = create_engine(scratch_database_url)
    assert {"users", "events", "bookings"} <= set(inspect(engine).get_table_names())
    engine.dispose()
