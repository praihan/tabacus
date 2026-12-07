"""Authoring words and immutable descriptions of changes to a Circle."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from tabacus_rules.dates import CalendarDate, Instant
from tabacus_rules.ids import DefinitionId, SplitId

from .amounts import Money


@dataclass(frozen=True)
class Member:
    """A reference to a member by group-member ID.

    Equality and hashing use the ID. The name is for display, and the selected group
    determines whose balance or entry the ID refers to.
    """

    id: int
    name: str = field(compare=False)

    def pays(self, recipient: Member, amount: Money, *, on: CalendarDate, id: str) -> Draft:
        """Describe money this member sent to another member in the selected group.

        on is the day the payment took place. Add the recorder and the time of entry
        with recorded_by(). Execution validates the payment.
        """
        return Draft(Pay(id, self, recipient, amount, on))

    def pays_for(self, id: str, amount: Money, *, on: CalendarDate, split: ExpenseSplit) -> Draft:
        """Describe an expense this member paid in full. The supplied split
        determines who shares the cost.
        """
        return expense(id).charge(amount, on=on, paid_by=self, split=split)


def member(name: str, *, id: int) -> Member:
    """Refer to a group member by ID and supply their display name. Reusing an ID in
    another group resolves it in that group's ledger.
    """
    return Member(id, name)


@dataclass(frozen=True)
class CircleSpec:
    """A Circle's name and founding members. Execution uses this declaration to create
    the group's initial empty ledger.
    """

    name: str
    members: tuple[Member, ...]


def circle(name: str, *, members: Sequence[Member]) -> CircleSpec:
    """Declare a Circle with fixed founding members. The member list is copied, and
    duplicate group-member IDs raise ValueError.
    """
    if len(set(members)) != len(members):
        raise ValueError("Each founding member needs a distinct group-member ID.")
    return CircleSpec(name, tuple(members))


class CurrentGroup:
    """The subject of an expectation about the group selected for a step. Use
    expect(group) in a story.
    """


group = CurrentGroup()
"""Use expect(group) to check the selected Circle. Its scope comes from the story or from
in_group(key).
"""


@dataclass(frozen=True)
class Transfer:
    """One proposed settlement payment, identified by sender, recipient, and amount. A
    suggestion has no effect on the ledger.
    """

    sender: Member
    recipient: Member
    amount: Money


def transfer(sender: Member, recipient: Member, amount: Money) -> Transfer:
    """Describe one transfer to compare with a settlement suggestion. Pass transfers to
    expect(group).suggests(...) in the expected order.
    """
    return Transfer(sender, recipient, amount)


type ShareWeights = frozendict[Member, int]
"""Each participant's relative weight in a split. A weight of 2 gives that member twice
the share of a member with weight 1, before rounding.
"""

type AmountsByMember = frozendict[Member, Money]
"""An immutable mapping from members to money. The field identifies the amounts as payer
contributions, allocated shares, or signed balances.
"""


def equal_shares(*people: Member) -> ShareWeights:
    """Give each listed member one share. The returned weights capture those
    participants when the agreement is declared.

    >>> from casebook import equal_shares, member
    >>> jo, maya = member("Jo", id=1), member("Maya", id=2)
    >>> equal_shares(maya, jo) == {jo: 1, maya: 1}
    True
    """
    return frozendict.fromkeys(people, 1)


@dataclass(frozen=True)
class NamedSplit:
    """A reference to a named split in the selected group. An expense's date determines
    which dated definition supplies its weights.
    """

    id: SplitId

    def definition(self, id: str) -> DatedDefinition:
        """Refer to one dated definition of this split by its own ID. Use starts_on() to
        enter its terms or correct_to() to edit them.
        """
        return DatedDefinition(split_id=self.id, id=DefinitionId(id))


def named_split(id: str) -> NamedSplit:
    """Refer to a named split by ID in the selected group. Its dated definitions can be
    shared by multiple expenses.
    """
    return NamedSplit(id=SplitId(id))


@dataclass(frozen=True)
class DatedDefinition:
    """A reference to a particular version of a named split. Its definition ID
    identifies the terms a correction will revise.
    """

    split_id: SplitId
    id: DefinitionId

    def starts_on(self, day: CalendarDate, *, weights: Mapping[Member, int]) -> Draft:
        """Describe the terms that take effect at the start of day. The supplied mapping
        gives the complete set of participants and their relative weights.
        """
        return Draft(DefineTerms(definition=self, on=day, weights=frozendict(weights)))

    def correct_to(self, weights: Mapping[Member, int]) -> Draft:
        """Replace the participants and weights of this definition. When accepted, the
        edit affects expenses that use this definition, including expenses already entered.
        """
        return Draft(CorrectTerms(definition_id=self.id, weights=frozendict(weights)))


type ExpenseSplit = NamedSplit | Mapping[Member, int]
"""An expense can use a named split or one-off weights keyed by member."""

type SplitAgreement = NamedSplit | ShareWeights
"""The agreement kept on an expense. A named split uses the definition in effect on
the expense date. A one-off split keeps the weights supplied at entry.
"""

type ExpensePayers = Member | Mapping[Member, Money]
"""An expense can specify one member who paid in full or the exact amount each payer contributed."""

type Payers = Member | AmountsByMember
"""Payer information captured in an action: one member or an immutable mapping of members to
amounts.
"""


def _payers(paid_by: ExpensePayers) -> Payers:
    return paid_by if isinstance(paid_by, Member) else frozendict(paid_by)


@dataclass(frozen=True)
class ExpenseRef:
    """A reference to one expense in the selected group. Use the same reference to enter,
    correct, and check the expense.
    """

    id: str

    def charge(
        self, amount: Money, *, on: CalendarDate, paid_by: ExpensePayers, split: ExpenseSplit
    ) -> Draft:
        """Describe a new expense. paid_by gives the money paid to the merchant.
        split gives the agreement for sharing the expense.

        on is the expense date. Payer amounts and one-off weights are copied when the
        action is declared. Execution checks whether the selected group can accept
        the expense.
        """
        agreement = split if isinstance(split, NamedSplit) else frozendict(split)
        return Draft(Charge(self, amount, on, _payers(paid_by), agreement))

    def correct_charge(self, amount: Money, *, paid_by: ExpensePayers | None = None) -> Draft:
        """Describe a change to this expense's total, preserving its date and split
        agreement.

        With paid_by omitted, a sole payer covers the new charge. Existing exact
        contributions from multiple payers must still add up to the new charge.
        Supply revised payer amounts when the total changes.
        """
        return Draft(CorrectCharge(self, amount, None if paid_by is None else _payers(paid_by)))


def expense(id: str) -> ExpenseRef:
    """Refer to an expense by its ID in the selected group. The same reference works in
    actions and in expect().
    """
    return ExpenseRef(id)


def add_expense(
    id: str, amount: Money, *, on: CalendarDate, split: ExpenseSplit, paid_by: ExpensePayers
) -> Draft:
    """Describe a new expense by ID, date, payers, and split. This is the function
    form of expense(id).charge(...).
    """
    return expense(id).charge(amount, on=on, paid_by=paid_by, split=split)


@dataclass(frozen=True)
class Payment:
    """A reference to one recorded transfer in the selected group. Use expect() to check
    its amount, payment date, or recorder.
    """

    id: str


def payment(id: str) -> Payment:
    """Refer to a payment by its ID in the selected group. Execution looks up the
    payment when a check uses the reference.
    """
    return Payment(id)


@dataclass(frozen=True)
class Pay:
    """A declared transfer between two group members. sender and recipient describe the
    money exchanged, and on is the payment date.
    """

    id: str
    sender: Member
    recipient: Member
    amount: Money
    on: CalendarDate


@dataclass(frozen=True)
class DefineTerms:
    """A new dated definition of a named split. Its weights identify all participating
    members from the start of its effective date.
    """

    definition: DatedDefinition
    on: CalendarDate
    weights: ShareWeights


@dataclass(frozen=True)
class CorrectTerms:
    """A correction to the weights of one existing definition. The definition keeps its
    ID and effective date.
    """

    definition_id: DefinitionId
    weights: ShareWeights


@dataclass(frozen=True)
class Charge:
    """A new expense with its charge, date, payer contributions, and split
    agreement. A named split is resolved using the expense date.
    """

    expense: ExpenseRef
    amount: Money
    on: CalendarDate
    paid_by: Payers
    split: SplitAgreement


@dataclass(frozen=True)
class CorrectCharge:
    """A correction to the charge on an existing expense. paid_by supplies replacement
    payer information when given. The expense keeps its ID, date, and split.
    """

    expense: ExpenseRef
    amount: Money
    paid_by: Payers | None = None


type Action = Pay | DefineTerms | CorrectTerms | Charge | CorrectCharge
"""A proposed change to an expense, payment, or named split. A RecordedAction pairs it with its
recorder and recording instant.
"""


@dataclass(frozen=True)
class RecordedAction:
    """An action paired with the person who recorded it and the recording instant.

    In a story, yielding this declaration asks the runner to attempt it. In a
    snapshot's history, it describes an edit already accepted by the group. History
    uses UTC for the recording instant.
    """

    action: Action
    recorder: Member
    at: Instant


@dataclass(frozen=True)
class Draft:
    """An action awaiting a recorder and recording instant. Call recorded_by() to make
    it a step that a story can yield.
    """

    action: Action

    def recorded_by(self, editor: Member, *, at: Instant) -> RecordedAction:
        """Name the member who entered this action and when they recorded it.

        Jo pays Maya on Saturday. Maya records the payment on Sunday.

        >>> from casebook import day, dollars, instant, member
        >>> jo = member("Jo", id=1)
        >>> maya = member("Maya", id=2)
        >>> payment = jo.pays(maya, dollars(10), on=day("2026-09-12"), id="lunch")
        >>> entry = payment.recorded_by(maya, at=instant("2026-09-13 09:00Z"))
        >>> entry.recorder == maya
        True

        Supply the recording instant. The runner attempts the action when
        the story yields it.
        """
        return RecordedAction(self.action, editor, at)
