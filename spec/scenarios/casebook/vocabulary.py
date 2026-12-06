"""Authoring words for the people, agreements, bills, and payments in a Circle."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime

from tabacus import (
    AddExpense,
    CalendarDate,
    Change,
    Circle,
    DefineSplit,
    DefinitionId,
    Edit,
    EditSplitDefinition,
    ExpenseId,
    Instant,
    MemberId,
    NonNegativeCents,
    PaymentId,
    PositiveCents,
    RecordPayment,
    ShareWeight,
    SplitId,
    SplitWeights,
    Transfer,
)

from .amounts import Money


@dataclass(frozen=True)
class _Action:
    change: Change

    def recorded_by(self, editor: Member, *, at: str) -> Edit:
        return Edit(editor.id, self.change, Instant(datetime.fromisoformat(at)))


@dataclass(frozen=True)
class Member:
    id: MemberId
    name: str

    def pays(self, recipient: Member, amount: Money, *, on: str, id: str) -> _Action:
        return _Action(
            RecordPayment(
                payment_id=PaymentId(id),
                date=CalendarDate(date.fromisoformat(on)),
                sender=self.id,
                recipient=recipient.id,
                amount_cents=PositiveCents(amount.cents),
            )
        )

    def covers_bill(self, id: str, amount: Money, *, on: str, split: NamedSplit) -> _Action:
        return _Action(
            AddExpense(
                expense_id=ExpenseId(id),
                date=CalendarDate(date.fromisoformat(on)),
                charge_cents=NonNegativeCents(amount.cents),
                paid_by=self.id,
                split_id=split.id,
            )
        )


def member(name: str, *, id: int) -> Member:
    return Member(MemberId(id), name)


def transfer(sender: Member, recipient: Member, amount: Money) -> Transfer:
    """One expected transfer in a settlement plan."""
    return Transfer(sender.id, recipient.id, PositiveCents(amount.cents))


def circle(name: str, *, members: Sequence[Member]) -> Circle:
    names = {person.id: person.name for person in members}
    if len(names) != len(members):
        raise ValueError("Each founding member needs a distinct group-member ID.")
    return Circle.create(name, names)


class CurrentGroup:
    """The Circle at the current step of a scenario."""


group = CurrentGroup()


def _weights(shares: Mapping[Member, int]) -> SplitWeights:
    return SplitWeights({person.id: ShareWeight(weight) for person, weight in shares.items()})


def equal_shares(*people: Member) -> Mapping[Member, int]:
    return frozendict.fromkeys(people, 1)


@dataclass(frozen=True)
class DatedDefinition:
    split_id: SplitId
    id: DefinitionId

    def starts_on(self, day: str, *, shares: Mapping[Member, int]) -> _Action:
        return _Action(
            DefineSplit(
                self.split_id, self.id, CalendarDate(date.fromisoformat(day)), _weights(shares)
            )
        )

    def correct_to(self, shares: Mapping[Member, int]) -> _Action:
        return _Action(EditSplitDefinition(self.id, _weights(shares)))


@dataclass(frozen=True)
class NamedSplit:
    id: SplitId

    def definition(self, id: str) -> DatedDefinition:
        return DatedDefinition(self.id, DefinitionId(id))


def named_split(id: str) -> NamedSplit:
    return NamedSplit(SplitId(id))


@dataclass(frozen=True)
class ExpenseRef:
    """An expense ID to look up in the current Circle."""

    id: ExpenseId


def expense(id: str) -> ExpenseRef:
    """Refer to an expense by ID for use in expect(expense(...))."""
    return ExpenseRef(ExpenseId(id))


@dataclass(frozen=True)
class Payment:
    id: PaymentId


def payment(id: str) -> Payment:
    return Payment(PaymentId(id))
