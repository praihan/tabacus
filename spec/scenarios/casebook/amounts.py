"""Monetary amounts for Casebook actions and expectations."""

from dataclasses import dataclass


def _reject_bool(value: int) -> None:
    if isinstance(value, bool):
        raise TypeError("A monetary amount cannot be a boolean.")


@dataclass(frozen=True, slots=True, kw_only=True)
class Money:
    """A signed monetary value expressed in whole cents.

    >>> dollars(5) == cents(500)
    True
    """

    cents: int

    def __post_init__(self) -> None:
        _reject_bool(self.cents)


def dollars(value: int) -> Money:
    """Express a whole-dollar amount.

    >>> dollars(40)
    Money(cents=4000)
    """
    _reject_bool(value)
    return Money(cents=value * 100)


def cents(value: int) -> Money:
    """Express an exact number of cents.

    >>> cents(1)
    Money(cents=1)
    >>> cents(-1)
    Money(cents=-1)
    """
    return Money(cents=value)
