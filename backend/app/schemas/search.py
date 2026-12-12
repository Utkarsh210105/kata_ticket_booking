"""Query parameters for event search."""
from datetime import date, datetime, time, timezone
from decimal import Decimal

from pydantic import (
    AwareDatetime,
    BaseModel,
    Field,
    TypeAdapter,
    ValidationInfo,
    field_validator,
    model_validator,
)

from app.models import EventCategory

_AWARE_DATETIME = TypeAdapter(AwareDatetime)


class EventSearchParams(BaseModel):
    """All filters are optional and combine with AND."""

    q: str | None = None  # part of the event name
    venue: str | None = None  # part of the venue name
    category: EventCategory | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    min_price: Decimal | None = Field(None, ge=0)
    max_price: Decimal | None = Field(None, ge=0)
    limit: int = Field(50, ge=1, le=200)
    offset: int = Field(0, ge=0, le=2**31 - 1)

    @field_validator("*", mode="before")
    @classmethod
    def _blank_means_not_set(cls, value):
        """Forms submit empty inputs as ""; treat those as absent."""
        if isinstance(value, str):
            return value.strip() or None
        return value

    @field_validator("date_from", "date_to", mode="before")
    @classmethod
    def _parse_bound(cls, value: str | None, info: ValidationInfo):
        """Accept a date (whole UTC day, inclusive) or a datetime with a timezone."""
        if value is None or not value.strip():
            return None
        value = value.strip()
        if len(value) == len("YYYY-MM-DD"):
            end_of_day = info.field_name == "date_to"
            return datetime.combine(
                date.fromisoformat(value), time.max if end_of_day else time.min, timezone.utc
            )
        return _AWARE_DATETIME.validate_python(value)

    @model_validator(mode="after")
    def _ranges_are_ordered(self):
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from must not be after date_to")
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price must not be greater than max_price")
        return self
