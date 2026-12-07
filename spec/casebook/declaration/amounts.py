"""Monetary amounts for Casebook actions and expectations."""

from dataclasses import dataclass


def _reject_bool(value: int) -> None:
    if isinstance(value, bool):
        raise TypeError("A monetary amount cannot be a boolean.")


@dataclass(frozen=True, slots=True, kw_only=True)
class Money:
    """A signed amount expressed in whole cents.

    Supply an integer. Zero and negative amounts are valid declaration inputs.
    Execution decides which amounts a particular action accepts. A boolean raises
    TypeError.

    >>> from casebook import cents, dollars
    >>> dollars(5) == cents(500)
    True
    """

    cents: int

    def __post_init__(self) -> None:
        _reject_bool(self.cents)


def dollars(value: int) -> Money:
    """Express a whole number of dollars as Money. Each dollar is 100 cents.

    >>> from casebook import dollars
    >>> dollars(-4).cents
    -400
    """
    _reject_bool(value)
    return Money(cents=value * 100)


def cents(value: int) -> Money:
    """Express an integer number of cents as Money, preserving its sign.

    >>> from casebook import cents
    >>> cents(1).cents
    1
    """
    return Money(cents=value)
