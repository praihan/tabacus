"""CalendarDate is the day assigned to a ledger entry. Instant marks when the
group accepted a change.

A payment's date is the day the transfer took place, the agreement took
effect or the debt was forgiven. The payment counts toward balances as
soon as it is recorded.

Related design

- [Ledger dates](../design/ledger.md#dates)
- [Recording payments](../design/payments.md#recording)
- [Edit history](../design/ledger.md#history)
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import final

from ._errors import RuleViolation


@final
@dataclass(frozen=True, order=True)
class CalendarDate:
    """A calendar day for an expense, payment, or split definition.

    Supply a datetime.date. Days compare in calendar order. Passing a datetime,
    even at midnight, raises RuleViolation. The caller chooses the intended day.
    """

    value: date

    def __post_init__(self) -> None:
        if isinstance(self.value, datetime):
            raise RuleViolation("CalendarDate requires a date without a time.")


@final
@dataclass(frozen=True)
class Instant:
    """A caller-supplied recording instant. Supply a timezone-aware datetime.

    value holds the equivalent UTC time. A datetime without an offset raises
    RuleViolation. History keeps acceptance order even when instants compare equal.

    >>> from datetime import UTC, datetime, timedelta, timezone
    >>> from tabacus_rules import Instant
    >>> west = timezone(timedelta(hours=-8))
    >>> local = Instant(datetime(2026, 9, 12, 17, tzinfo=west))
    >>> local == Instant(datetime(2026, 9, 13, 1, tzinfo=UTC))
    True
    """

    value: datetime

    def __post_init__(self) -> None:
        stamp = self.value
        if stamp.utcoffset() is None:
            raise RuleViolation("Instant requires a datetime with a timezone.")
        object.__setattr__(self, "value", stamp.astimezone(UTC))
