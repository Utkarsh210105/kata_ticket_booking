"""Authentication business rules."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import EmailTakenError
from app.core.security import hash_password
from app.models import User, UserRole
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, session: Session):
        self._session = session
        self._users = UserRepository(session)

    def register(self, name: str, email: str, password: str) -> User:
        if self._users.get_by_email(email):
            raise EmailTakenError()
        user = User(name=name, email=email, password_hash=hash_password(password), role=UserRole.CUSTOMER)
        try:
            return self._users.add(user)
        except IntegrityError as exc:  # two registrations raced past the check above
            self._session.rollback()
            raise EmailTakenError() from exc
