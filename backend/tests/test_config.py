import pytest

from app.config import Settings


@pytest.mark.parametrize(
    "given",
    [
        # What hosting providers (Supabase, Render, Heroku) show in their dashboards.
        "postgresql://user:secret@db.example.com:5432/app",
        "postgres://user:secret@db.example.com:5432/app",
        "postgresql+psycopg://user:secret@db.example.com:5432/app",
    ],
)
def test_database_url_always_selects_the_installed_driver(given):
    settings = Settings(database_url=given, jwt_secret="x")

    assert settings.database_url == "postgresql+psycopg://user:secret@db.example.com:5432/app"
