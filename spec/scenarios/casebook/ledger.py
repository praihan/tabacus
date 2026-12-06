"""Observations of a Circle and its bill breakdowns for Casebook stories."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass

from tabacus import Circle, Edit, ExpenseId, ExpenseView, RuleViolation, Transfer, explore

from .declarations import Expectation
from .vocabulary import DatedDefinition, Member


@dataclass(frozen=True)
class Bill:
    id: ExpenseId


def bill(id: str) -> Bill:
    return Bill(ExpenseId(id))


class CurrentGroup:
    """The Circle at the current step of a scenario."""


group = CurrentGroup()


def _equal[T](label: str, expected: T, actual: T) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {label} to be {expected!r}, found {actual!r}.")


@dataclass(frozen=True)
class BillExpectations:
    bill: Bill

    def _breakdown(self, circle: Circle) -> ExpenseView:
        expenses = explore(circle).expenses
        if self.bill.id not in expenses:
            raise AssertionError(f"Bill {self.bill.id!r} is missing from {circle.name}.")
        return expenses[self.bill.id]

    def has_shares(self, shares: Mapping[Member, int]) -> Expectation:
        expected = {person.id: cents for person, cents in shares.items()}

        def check(circle: Circle) -> None:
            _equal(f"shares for {self.bill.id!r}", expected, self._breakdown(circle).shares_cents)

        return Expectation(check)

    def uses_definition(self, definition: DatedDefinition) -> Expectation:
        def check(circle: Circle) -> None:
            _equal(
                f"definition for {self.bill.id!r}",
                definition.id,
                self._breakdown(circle).definition_id,
            )

        return Expectation(check)


@dataclass(frozen=True)
class GroupExpectations:
    """Use the active snapshot, or a particular Circle named by the author."""

    snapshot: Circle | None = None

    def _observes[T](self, label: str, expected: T, read: Callable[[Circle], T]) -> Expectation:
        def check(active: Circle) -> None:
            target = self.snapshot if self.snapshot is not None else active
            _equal(f"{target.name}'s {label}", expected, read(target))

        return Expectation(check)

    def has_balances(self, balances: Mapping[Member, int]) -> Expectation:
        expected = {person.id: cents for person, cents in balances.items()}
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

        def check(active: Circle) -> None:
            target = self.snapshot if self.snapshot is not None else active
            try:
                edit = attempt()
                target.with_change(edit.change, by=edit.by, recorded_at=edit.recorded_at)
            except RuleViolation as error:
                _equal("rejection message", because, str(error))
            else:
                raise AssertionError(f"Expected {target.name} to reject the entry: {because}")

        return Expectation(check)
