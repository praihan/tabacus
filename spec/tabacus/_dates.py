"""Value types for effective calendar days and edit history instants."""

from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import final

from ._errors import RuleViolation


@final
@dataclass(frozen=True, order=True)
class CalendarDate:
    """A calendar day used for a bill, payment, or split definition."""

    value: date

    def __post_init__(self) -> None:
        if isinstance(self.value, datetime):
            raise RuleViolation("CalendarDate requires a date without a time.")


@final
@dataclass(frozen=True)
class Instant:
    """A caller-supplied instant, stored in UTC."""

    value: datetime

    def __post_init__(self) -> None:
        stamp = self.value
        if stamp.utcoffset() is None:
            raise RuleViolation("Instant requires a datetime with a timezone.")
        object.__setattr__(self, "value", stamp.astimezone(UTC))
