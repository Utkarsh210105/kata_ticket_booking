"""Create the admin account.

Usage (from backend/):  python -m scripts.seed
Reads ADMIN_EMAIL and ADMIN_PASSWORD from the environment or the root .env.
"""
import os
import sys
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.security import hash_password
from app.database import make_engine
from app.models import User, UserRole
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


def main() -> None:
    env = {**dotenv_values(_ENV_FILE), **os.environ}
    email, password = env.get("ADMIN_EMAIL"), env.get("ADMIN_PASSWORD")
    if not email or not password:
        sys.exit("Set ADMIN_EMAIL and ADMIN_PASSWORD (see .env.example).")
    with Session(make_engine(get_settings().database_url)) as session:
        created = seed_admin(session, email, password)
    print("Admin account created." if created else "Admin account already exists.")


if __name__ == "__main__":
    main()
