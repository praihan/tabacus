"""Authoring words and immutable descriptions of changes to a Circle."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from .amounts import Money


@dataclass(frozen=True)
class Member:
    id: int
    name: str = field(compare=False)

    def pays(self, recipient: Member, amount: Money, *, on: str, id: str) -> Draft:
        return Draft(Pay(id, self, recipient, amount, on))

    def pays_for(self, id: str, amount: Money, *, on: str, split: BillSplit) -> Draft:
        return expense(id).charge(amount, on=on, paid_by=self, split=split)


def member(name: str, *, id: int) -> Member:
    return Member(id, name)


@dataclass(frozen=True)
class CircleSpec:
    name: str
    members: tuple[Member, ...]


def circle(name: str, *, members: Sequence[Member]) -> CircleSpec:
    if len(set(members)) != len(members):
        raise ValueError("Each founding member needs a distinct group-member ID.")
    return CircleSpec(name, tuple(members))


class CurrentGroup:
    """The group selected for this step."""


group = CurrentGroup()


@dataclass(frozen=True)
class Transfer:
    sender: Member
    recipient: Member
    amount: Money


def transfer(sender: Member, recipient: Member, amount: Money) -> Transfer:
    return Transfer(sender, recipient, amount)


def equal_shares(*people: Member) -> frozendict[Member, int]:
    return frozendict.fromkeys(people, 1)


@dataclass(frozen=True)
class NamedSplit:
    id: str

    def definition(self, id: str) -> DatedDefinition:
        return DatedDefinition(self.id, id)


def named_split(id: str) -> NamedSplit:
    return NamedSplit(id)


@dataclass(frozen=True)
class DatedDefinition:
    split_id: str
    id: str

    def starts_on(self, day: str, *, shares: Mapping[Member, int]) -> Draft:
        return Draft(DefineTerms(self, day, frozendict(shares)))

    def correct_to(self, shares: Mapping[Member, int]) -> Draft:
        return Draft(CorrectTerms(self.id, frozendict(shares)))


type BillSplit = NamedSplit | Mapping[Member, int]
type BillPayers = Member | Mapping[Member, Money]
type Payers = Member | frozendict[Member, Money]


def _payers(paid_by: BillPayers) -> Payers:
    return paid_by if isinstance(paid_by, Member) else frozendict(paid_by)


@dataclass(frozen=True)
class ExpenseRef:
    id: str

    def charge(self, amount: Money, *, on: str, paid_by: BillPayers, split: BillSplit) -> Draft:
        agreement = split if isinstance(split, NamedSplit) else frozendict(split)
        return Draft(Charge(self, amount, on, _payers(paid_by), agreement))

    def correct_charge(self, amount: Money, *, paid_by: BillPayers | None = None) -> Draft:
        return Draft(CorrectCharge(self, amount, None if paid_by is None else _payers(paid_by)))


def expense(id: str) -> ExpenseRef:
    return ExpenseRef(id)


def add_expense(id: str, amount: Money, *, on: str, split: BillSplit, paid_by: BillPayers) -> Draft:
    return expense(id).charge(amount, on=on, paid_by=paid_by, split=split)


@dataclass(frozen=True)
class Payment:
    id: str


def payment(id: str) -> Payment:
    return Payment(id)


@dataclass(frozen=True)
class Pay:
    id: str
    sender: Member
    recipient: Member
    amount: Money
    on: str


@dataclass(frozen=True)
class DefineTerms:
    definition: DatedDefinition
    on: str
    shares: frozendict[Member, int]


@dataclass(frozen=True)
class CorrectTerms:
    definition_id: str
    shares: frozendict[Member, int]


@dataclass(frozen=True)
class Charge:
    expense: ExpenseRef
    amount: Money
    on: str
    paid_by: Payers
    split: NamedSplit | frozendict[Member, int]


@dataclass(frozen=True)
class CorrectCharge:
    expense: ExpenseRef
    amount: Money
    paid_by: Payers | None = None


type Action = Pay | DefineTerms | CorrectTerms | Charge | CorrectCharge


@dataclass(frozen=True)
class RecordedAction:
    action: Action
    recorder: Member
    at: str


@dataclass(frozen=True)
class Draft:
    action: Action

    def recorded_by(self, editor: Member, *, at: str) -> RecordedAction:
        return RecordedAction(self.action, editor, at)
