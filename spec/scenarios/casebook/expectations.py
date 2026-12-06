"""Expectations observe the current snapshot when the runner reaches their step."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime
from typing import overload

from tabacus import CalendarDate, Circle, Instant, PositiveCents, RecordPayment, explore

from .amounts import Money
from .declarations import Expectation
from .ledger import CurrentGroup, ExpenseExpectations, ExpenseRef, GroupExpectations
from .vocabulary import Member, Payment


def _money(cents: int) -> str:
    whole, fraction = divmod(abs(cents), 100)
    return f"${whole:,}.{fraction:02d}"


def _position(cents: int) -> str:
    if cents == 0:
        return "is settled"
    verb = "owes" if cents < 0 else "can collect"
    return f"{verb} {_money(cents)}"


def _positive_cents(amount: Money) -> int:
    if amount.cents <= 0:
        raise ValueError(
            "owes() and can_collect() require a positive amount. "
            "Use is_settled() for a zero balance."
        )
    return amount.cents


@dataclass(frozen=True)
class _MemberExpectations:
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
            f"owes {_money(expected)}",
            lambda balance: balance < 0 and abs(balance) == expected,
        )

    def can_collect(self, amount: Money) -> Expectation:
        """Check how much this member can collect in the current group."""
        expected = _positive_cents(amount)
        return self._balance(
            f"can collect {_money(expected)}",
            lambda balance: balance > 0 and balance == expected,
        )

    def is_settled(self) -> Expectation:
        return self._balance("is settled", lambda balance: balance == 0)


@dataclass(frozen=True)
class _PaymentExpectations:
    payment: Payment

    def _entry(self, circle: Circle) -> RecordPayment:
        for entry in circle.payments:
            if entry.payment_id == self.payment.id:
                return entry
        raise AssertionError(f"Payment {self.payment.id!r} is missing from {circle.name}.")

    def was_paid_on(self, day: str) -> Expectation:
        expected = CalendarDate(date.fromisoformat(day))

        def check(circle: Circle) -> None:
            actual = self._entry(circle).date
            if actual != expected:
                raise AssertionError(
                    f"Expected {self.payment.id!r} to be paid on {day}, found {actual.value}."
                )

        return Expectation(check)

    def has_amount(self, amount: Money) -> Expectation:
        expected = PositiveCents(amount.cents)

        def check(circle: Circle) -> None:
            actual = self._entry(circle).amount_cents
            if actual != expected:
                raise AssertionError(
                    f"Expected payment {self.payment.id!r} to be {_money(expected)}, "
                    f"found {_money(actual)}."
                )

        return Expectation(check)

    def was_recorded_by(self, person: Member, *, at: str | None = None) -> Expectation:
        expected_time = Instant(datetime.fromisoformat(at)) if at is not None else None

        def check(circle: Circle) -> None:
            for edit in circle.history:
                if (
                    isinstance(edit.change, RecordPayment)
                    and edit.change.payment_id == self.payment.id
                ):
                    if edit.by != person.id:
                        raise AssertionError(
                            f"Expected {person.name} (ID {person.id}) to record "
                            f"payment {self.payment.id!r}, found {circle.members[edit.by]} "
                            f"(ID {edit.by})."
                        )
                    if expected_time is not None and edit.recorded_at != expected_time:
                        raise AssertionError(
                            f"Expected {self.payment.id!r} to be recorded at {at}, "
                            f"found {edit.recorded_at.value.isoformat()}."
                        )
                    return
            raise AssertionError(f"No recording of payment {self.payment.id!r} in {circle.name}.")

        return Expectation(check)


@overload
def expect(subject: Member) -> _MemberExpectations: ...


@overload
def expect(subject: Payment) -> _PaymentExpectations: ...


@overload
def expect(subject: ExpenseRef) -> ExpenseExpectations: ...


@overload
def expect(subject: CurrentGroup) -> GroupExpectations: ...


def expect(
    subject: object,
) -> _MemberExpectations | _PaymentExpectations | ExpenseExpectations | GroupExpectations:
    """Select checks for a member, payment, expense reference, or the current group."""
    match subject:
        case Member():
            return _MemberExpectations(subject)
        case Payment():
            return _PaymentExpectations(subject)
        case ExpenseRef():
            return ExpenseExpectations(subject)
        case CurrentGroup():
            return GroupExpectations()
        case _:
            raise TypeError(
                f"expect() received {type(subject).__name__}. "
                "Pass a member, payment, expense reference, or group."
            )
