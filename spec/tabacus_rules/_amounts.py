"""Whole-cent amounts distinguish expense costs and contributions from member payments.

Related design

- [Expense amounts](../design/expenses.md#recording)
- [Payment requirements](../design/payments.md#recording)
"""

from typing import Self, final

from ._errors import RuleViolation


def _validated_int[T: int](cls: type[T], value: int, *, minimum: int | None, error: str) -> T:
    """Return an existing instance or wrap a plain integer, checking any lower bound."""
    if isinstance(value, cls):
        return value
    if type(value) is not int or (minimum is not None and value < minimum):
        raise RuleViolation(error)
    return int.__new__(cls, value)


@final
class SignedCents(int):
    """A contribution in whole cents, including zero and negative amounts.

    A negative contribution means the member received more from the
    merchant than they paid.
    """

    def __new__(cls, value: int) -> Self:
        return _validated_int(
            cls,
            value,
            minimum=None,
            error="A contribution must be a whole number of cents.",
        )


@final
class NonNegativeCents(int):
    """A final cost or exact share in whole cents. Zero is valid.

    Supply a plain integer of at least zero or an existing NonNegativeCents.
    Booleans, fractional values, and other amount types raise RuleViolation.
    """

    def __new__(cls, value: int) -> Self:
        return _validated_int(
            cls,
            value,
            minimum=0,
            error="A final cost or exact share must be a nonnegative number of whole cents.",
        )


@final
class PositiveCents(int):
    """A whole-cent payment amount of at least one cent, used for recorded and suggested payments.

    Supply a positive plain integer or an existing PositiveCents. Zero, booleans,
    fractional values, and other amount types raise RuleViolation.
    """

    def __new__(cls, value: int) -> Self:
        return _validated_int(
            cls,
            value,
            minimum=1,
            error="A payment amount must be a positive number of whole cents.",
        )
