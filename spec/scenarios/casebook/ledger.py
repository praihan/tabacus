"""Observations of a Circle and its expense breakdowns for Casebook stories."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from tabacus import Circle, Edit, ExpenseId, ExpenseView, RuleViolation, Transfer, explore

from .amounts import Money
from .declarations import Expectation
from .vocabulary import DatedDefinition, Member


@dataclass(frozen=True)
class ExpenseRef:
    """An expense ID to look up in the current Circle."""

    id: ExpenseId


def expense(id: str) -> ExpenseRef:
    """Refer to an expense by ID for use in expect(expense(...))."""
    return ExpenseRef(ExpenseId(id))


class CurrentGroup:
    """The Circle at the current step of a scenario."""


group = CurrentGroup()


def _equal[T](label: str, expected: T, actual: T) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {label} to be {expected!r}, found {actual!r}.")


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
            _equal(
                f"shares for {self.expense.id!r}", expected, self._breakdown(circle).shares_cents
            )

        return Expectation(check)

    def uses_definition(self, definition: DatedDefinition) -> Expectation:
        def check(circle: Circle) -> None:
            _equal(
                f"definition for {self.expense.id!r}",
                definition.id,
                self._breakdown(circle).definition_id,
            )

        return Expectation(check)


class GroupExpectations:
    """Check the Circle selected for this step."""

    def _observes[T](self, label: str, expected: T, read: Callable[[Circle], T]) -> Expectation:
        def check(target: Circle) -> None:
            _equal(f"{target.name}'s {label}", expected, read(target))

        return Expectation(check)

    def has_balances(self, balances: Mapping[Member, Money]) -> Expectation:
        expected = {person.id: amount.cents for person, amount in balances.items()}
        return self._observes("balances in cents", expected, lambda c: explore(c).balances_cents)

    def suggests(self, *payments: Transfer) -> Expectation:
        return self._observes(
            "suggested payments", payments, lambda c: explore(c).suggested_payments
        )

    def has_history(self, *edits: Edit) -> Expectation:
        return self._observes("edit history", edits, lambda c: c.history)

    def has_edit_count(self, count: int) -> Expectation:
        return self._observes("edit count", count, lambda c: len(c.history))

    def rejects(self, attempt: Callable[[], Edit], *, because: str) -> Expectation:
        """Attempt the whole entry at this step, including its field validation."""

        def check(target: Circle) -> None:
            try:
                edit = attempt()
                target.with_change(edit.change, by=edit.by, recorded_at=edit.recorded_at)
            except RuleViolation as error:
                _equal("rejection message", because, str(error))
            else:
                raise AssertionError(f"Expected {target.name} to reject the entry: {because}")

        return Expectation(check)
