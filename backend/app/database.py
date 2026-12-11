"""SQLAlchemy engine/session plumbing."""
from collections.abc import Iterator

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Declarative base shared by all ORM models."""


def make_engine(database_url: str) -> Engine:
    """Build an engine; pool_pre_ping drops stale connections transparently."""
    return create_engine(database_url, pool_pre_ping=True)


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """FastAPI dependency yielding one session per request."""
    from app.config import get_settings

    engine = _engine_for(get_settings().database_url)
    with make_session_factory(engine)() as session:
        yield session


_engines: dict[str, Engine] = {}


def _engine_for(database_url: str) -> Engine:
    """Reuse one engine (and its pool) per URL for the life of the process."""
    if database_url not in _engines:
        _engines[database_url] = make_engine(database_url)
    return _engines[database_url]
