"""Calendar days and recording instants for Casebook stories."""

from datetime import date, datetime

from tabacus_rules.dates import CalendarDate, Instant


def day(text: str) -> CalendarDate:
    """Read an ISO calendar date for an expense, payment, or split definition.

    >>> from casebook import day
    >>> day("2028-02-29").value.isoformat()
    '2028-02-29'
    """
    return CalendarDate(date.fromisoformat(text))


def instant(text: str) -> Instant:
    """Read a recording instant with an explicit UTC offset.

    >>> from casebook import instant
    >>> instant("2026-10-01 17:00Z") == instant("2026-10-01 10:00-07:00")
    True
    """
    return Instant(datetime.fromisoformat(text))
