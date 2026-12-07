from typing import Self, final

from ._errors import RuleViolation


def _validated_int[T: int](cls: type[T], value: int, *, minimum: int, error: str) -> T:
    """Return an existing instance or wrap a plain integer that meets the minimum."""
    if isinstance(value, cls):
        return value
    if type(value) is not int or value < minimum:
        raise RuleViolation(error)
    return int.__new__(cls, value)


@final
class NonNegativeCents(int):
    """A bill total is a whole number of cents greater than or equal to zero.

    - A zero-cent bill is valid.
    - Booleans, fractional amounts, and negative amounts are invalid.
    """

    def __new__(cls, value: int) -> Self:
        return _validated_int(
            cls,
            value,
            minimum=0,
            error="A bill total must be a nonnegative number of whole cents.",
        )


@final
class PositiveCents(int):
    """A payment amount is a whole number of cents greater than zero.

    - The smallest valid amount is one cent.
    - Booleans, fractional amounts, zero, and negative amounts are invalid.
    """

    def __new__(cls, value: int) -> Self:
        return _validated_int(
            cls,
            value,
            minimum=1,
            error="A payment amount must be a positive number of whole cents.",
        )
