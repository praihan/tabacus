"""Expectations about a member's balance in the selected Circle."""

from collections.abc import Callable
from dataclasses import dataclass

from tabacus import Circle, explore

from ..amounts import Money
from ..steps import Expectation
from ..vocabulary import Member
from ._diagnostics import format_amount


def _position(cents: int) -> str:
    if cents == 0:
        return "is settled"
    verb = "owes" if cents < 0 else "can collect"
    return f"{verb} {format_amount(cents)}"


def _positive_cents(amount: Money) -> int:
    if amount.cents <= 0:
        raise ValueError(
            "owes() and can_collect() require a positive amount. "
            "Use is_settled() for a zero balance."
        )
    return amount.cents


@dataclass(frozen=True)
class MemberExpectations:
    person: Member

    def _balance(self, expected: str, matches: Callable[[int], bool]) -> Expectation:
        def check(circle: Circle) -> None:
            balances = explore(circle).balances_cents
            if self.person.id not in balances:
                raise AssertionError(f"{self.person.name} is missing from {circle.name}.")
            actual = balances[self.person.id]
            if not matches(actual):
                raise AssertionError(
                    f"Expected '{self.person.name} {expected}', "
                    f"observed '{self.person.name} {_position(actual)}'."
                )

        return Expectation(check)

    def owes(self, amount: Money) -> Expectation:
        """Check how much this member owes in the current group."""
        expected = _positive_cents(amount)
        return self._balance(
            f"owes {format_amount(expected)}",
            lambda balance: balance < 0 and abs(balance) == expected,
        )

    def can_collect(self, amount: Money) -> Expectation:
        """Check how much this member can collect in the current group."""
        expected = _positive_cents(amount)
        return self._balance(
            f"can collect {format_amount(expected)}",
            lambda balance: balance > 0 and balance == expected,
        )

    def is_settled(self) -> Expectation:
        return self._balance("is settled", lambda balance: balance == 0)
