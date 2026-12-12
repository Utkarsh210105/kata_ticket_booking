"""Shared path and query parameter types."""
from typing import Annotated

from fastapi import Path

MAX_DB_INT = 2**31 - 1

# Ids are PostgreSQL integers; anything outside that range cannot exist.
DbId = Annotated[int, Path(ge=1, le=MAX_DB_INT)]
