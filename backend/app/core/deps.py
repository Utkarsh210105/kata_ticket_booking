"""FastAPI dependencies for authentication and authorisation."""
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.core.exceptions import ForbiddenError, NotAuthenticatedError
from app.core.security import read_user_id
from app.database import get_db
from app.models import User, UserRole
from app.repositories.user_repository import UserRepository

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> User:
    user_id = read_user_id(credentials.credentials, settings) if credentials else None
    user = UserRepository(db).get_by_id(user_id) if user_id is not None else None
    if user is None:
        raise NotAuthenticatedError()
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    # The role is read from the database, so token contents cannot grant it.
    if user.role != UserRole.ADMIN:
        raise ForbiddenError()
    return user
