"""Expectations about a recorded payment in the selected Circle."""

from dataclasses import dataclass
from datetime import date, datetime

from tabacus import CalendarDate, Circle, Instant, PositiveCents, RecordPayment

from ..amounts import Money
from ..steps import Expectation
from ..vocabulary import Member, Payment
from ._diagnostics import format_amount


@dataclass(frozen=True)
class PaymentExpectations:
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
                    f"Expected payment {self.payment.id!r} to be {format_amount(expected)}, "
                    f"found {format_amount(actual)}."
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
