"""Expectations about an expense and the split that determines its shares."""

from collections.abc import Mapping
from dataclasses import dataclass

from tabacus import Circle, ExpenseView, explore

from ..amounts import Money
from ..steps import Expectation
from ..vocabulary import DatedDefinition, ExpenseRef, Member
from ._diagnostics import assert_equal


@dataclass(frozen=True)
class ExpenseExpectations:
    expense: ExpenseRef

    def _breakdown(self, circle: Circle) -> ExpenseView:
        expenses = explore(circle).expenses
        if self.expense.id not in expenses:
            raise AssertionError(f"Expense {self.expense.id!r} is missing from {circle.name}.")
        return expenses[self.expense.id]

    def has_shares(self, shares: Mapping[Member, Money]) -> Expectation:
        expected = {person.id: amount.cents for person, amount in shares.items()}

        def check(circle: Circle) -> None:
            assert_equal(
                f"shares for {self.expense.id!r}", expected, self._breakdown(circle).shares_cents
            )

        return Expectation(check)

    def uses_definition(self, definition: DatedDefinition) -> Expectation:
        def check(circle: Circle) -> None:
            assert_equal(
                f"definition for {self.expense.id!r}",
                definition.id,
                self._breakdown(circle).definition_id,
            )

        return Expectation(check)
