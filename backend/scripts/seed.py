"""Create the admin account and, optionally, demo events.

Usage (from backend/):  python -m scripts.seed [--demo]
Reads ADMIN_EMAIL and ADMIN_PASSWORD from the environment or the root .env.
"""
import os
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.security import hash_password
from app.database import make_engine
from app.models import Event, EventCategory, User, UserRole
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import RegisterRequest

_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


def seed_admin(session: Session, email: str, password: str, name: str = "Administrator") -> bool:
    """Create the admin if missing. Returns True when a new account was created."""
    data = RegisterRequest(name=name, email=email, password=password)  # same rules as sign-up
    users = UserRepository(session)
    existing = users.get_by_email(data.email)
    if existing:
        if existing.role != UserRole.ADMIN:
            raise ValueError(f"{data.email} already exists and is not an admin; use another email.")
        return False
    users.add(
        User(
            name=data.name,
            email=data.email,
            password_hash=hash_password(data.password),
            role=UserRole.ADMIN,
        )
    )
    return True


# (code, name, venue, category, days from now, price, seats)
_DEMO_EVENTS = [
    ("MUSIC-001", "Monsoon Beats Festival", "Phoenix Arena, Mumbai", EventCategory.CONCERT, 12, "1499.00", 250),
    ("MUSIC-002", "Sufi Night Under the Stars", "Garden Amphitheatre, Jaipur", EventCategory.CONCERT, 33, "899.00", 6),
    ("TECH-001", "PyCon Community Summit", "Convention Centre, Bengaluru", EventCategory.CONFERENCE, 21, "2500.00", 400),
    ("TECH-002", "Design Systems Conference", "Harbour Hall, Kochi", EventCategory.CONFERENCE, 48, "3200.00", 120),
    ("SPORT-001", "City Derby Final", "National Stadium, Delhi", EventCategory.SPORTS, 6, "750.00", 0),
    ("SPORT-002", "Half Marathon", "Marine Drive, Mumbai", EventCategory.SPORTS, 60, "500.00", 1000),
    ("STAGE-001", "Hamlet Reimagined", "Prithvi Theatre, Mumbai", EventCategory.THEATRE, 9, "650.00", 80),
    ("STAGE-002", "Comedy of Errors", "Town Hall, Pune", EventCategory.THEATRE, 27, "450.00", 150),
    ("MISC-001", "Street Food Carnival", "Exhibition Grounds, Hyderabad", EventCategory.OTHER, 17, "199.00", 800),
]


def seed_demo_events(session: Session) -> int:
    """Add the demo events that are missing. Returns how many were created."""
    events = EventRepository(session)
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    created = 0
    for code, name, venue, category, days, price, seats in _DEMO_EVENTS:
        if events.get_by_code(code):
            continue
        events.add(
            Event(
                event_code=code,
                name=name,
                venue=venue,
                category=category,
                starts_at=now + timedelta(days=days),
                ticket_price=Decimal(price),
                seats_available=seats,
            )
        )
        created += 1
    session.commit()
    return created


def main() -> None:
    env = {**dotenv_values(_ENV_FILE), **os.environ}
    email, password = env.get("ADMIN_EMAIL"), env.get("ADMIN_PASSWORD")
    if not email or not password:
        sys.exit("Set ADMIN_EMAIL and ADMIN_PASSWORD (see .env.example).")
    with Session(make_engine(get_settings().database_url)) as session:
        created = seed_admin(session, email, password)
        print("Admin account created." if created else "Admin account already exists.")
        if "--demo" in sys.argv:
            print(f"Demo events added: {seed_demo_events(session)}")


if __name__ == "__main__":
    main()
