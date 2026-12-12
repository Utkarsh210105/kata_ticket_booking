"""Authentication business rules."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import EmailTakenError, InvalidCredentialsError
from app.core.security import hash_password, verify_password
from app.models import User, UserRole
from app.repositories.user_repository import UserRepository


# Verified against when the email is unknown, so both failures take similar time.
_DUMMY_HASH = hash_password("timing-equaliser")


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

    def authenticate(self, email: str, password: str) -> User:
        user = self._users.get_by_email(email.strip())
        password_ok = verify_password(password, user.password_hash if user else _DUMMY_HASH)
        if user is None or not password_ok:
            raise InvalidCredentialsError()
        return user
