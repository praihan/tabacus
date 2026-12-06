"""Choose the available checks for a Casebook subject with expect(subject)."""

from typing import overload

from ..vocabulary import CurrentGroup, ExpenseRef, Member, Payment
from .expenses import ExpenseExpectations
from .groups import GroupExpectations
from .members import MemberExpectations
from .payments import PaymentExpectations

__all__ = ["expect"]


@overload
def expect(subject: Member) -> MemberExpectations: ...


@overload
def expect(subject: Payment) -> PaymentExpectations: ...


@overload
def expect(subject: ExpenseRef) -> ExpenseExpectations: ...


@overload
def expect(subject: CurrentGroup) -> GroupExpectations: ...


def expect(
    subject: object,
) -> MemberExpectations | PaymentExpectations | ExpenseExpectations | GroupExpectations:
    """Select checks for a member, payment, expense reference, or the current group."""
    match subject:
        case Member():
            return MemberExpectations(subject)
        case Payment():
            return PaymentExpectations(subject)
        case ExpenseRef():
            return ExpenseExpectations(subject)
        case CurrentGroup():
            return GroupExpectations()
        case _:
            raise TypeError(
                f"expect() received {type(subject).__name__}. "
                "Pass a member, payment, expense reference, or group."
            )
