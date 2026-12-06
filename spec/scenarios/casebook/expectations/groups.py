"""Expectations about the selected Circle's balances, settlement plan and history."""

from collections.abc import Callable, Mapping

from tabacus import Circle, Edit, RuleViolation, Transfer, explore

from ..amounts import Money
from ..steps import Expectation
from ..vocabulary import Member
from ._diagnostics import assert_equal


class GroupExpectations:
    """Check the Circle selected for this step."""

    def _observes[T](self, label: str, expected: T, read: Callable[[Circle], T]) -> Expectation:
        def check(target: Circle) -> None:
            assert_equal(f"{target.name}'s {label}", expected, read(target))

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
                assert_equal("rejection message", because, str(error))
            else:
                raise AssertionError(f"Expected {target.name} to reject the entry: {because}")

        return Expectation(check)
