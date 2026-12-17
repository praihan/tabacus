"""Authoring words and immutable descriptions of changes to a Circle."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, overload

from tabacus_rules.dates import CalendarDate, Instant
from tabacus_rules.ids import DefinitionId, SplitId

from . import expectations as checks
from .amounts import Money, cents

if TYPE_CHECKING:
    from .steps import ActionStep


def _positive(amount: Money) -> int:
    if amount.cents <= 0:
        raise ValueError(
            "owes() and can_collect() require a positive amount. Use is_settled() for a zero balance."
        )
    return amount.cents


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

    def owes(self, amount: Money) -> checks.BalanceEquals:
        """Require this member to owe exactly amount. Supply a positive amount. Use
        is_settled() for zero.
        """
        return checks.BalanceEquals(self, cents(-_positive(amount)))

    def can_collect(self, amount: Money) -> checks.BalanceEquals:
        """Require this member to be owed exactly amount. Supply a positive amount. Use
        is_settled() for zero.
        """
        return checks.BalanceEquals(self, cents(_positive(amount)))

    def is_settled(self) -> checks.BalanceEquals:
        """Require this member's net balance to be zero. Other members of the group can
        still have outstanding balances.
        """
        return checks.BalanceEquals(self, cents(0))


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
    """Check the Circle selected by the story or by in_group(key)."""

    def has_balances(self, balances: Mapping[Member, Money]) -> checks.BalancesEqual:
        """Require the complete balance for every member in the selected group. Positive
        amounts mean the member can collect, negative amounts mean they owe, and zero
        means they are settled.
        """
        return checks.BalancesEqual(frozendict(balances))

    def everyone_is_settled(self) -> checks.EveryoneSettled:
        """Require each member's individual balance to equal zero. Two opposite
        outstanding balances still fail this check.
        """
        return checks.EveryoneSettled()

    def suggests(self, *payments: Transfer) -> checks.SuggestionsEqual:
        """Require the complete settlement plan to match these transfers in order. With
        no arguments, require an empty plan.
        """
        return checks.SuggestionsEqual(payments)

    def has_history(self, *edits: RecordedAction) -> checks.HistoryEquals:
        """Require these exact edits, in acceptance order, to make up the group's entire
        history.

        Each comparison includes the action, recorder, and recording instant.
        Equivalent instants are compared in UTC. An invalid expected amount or share
        weight fails the check and appears in the trace with its reason. With no
        arguments, require an empty history.
        """
        return checks.HistoryEquals(edits)

    def has_edit_count(self, count: int) -> checks.EditCountEquals:
        """Require the group's history to contain exactly count accepted edits,
        including edits recorded during fixture setup. Supply a nonnegative whole number.
        """
        return checks.EditCountEquals(count)

    def has_payment_count(
        self,
        count: int,
        *,
        sender: Member | None = None,
        recipient: Member | None = None,
        after: Payment | None = None,
    ) -> checks.PaymentCountEquals:
        """Require exactly count accepted payments in the selected Circle so far.

        Include fixture payments. Expenses, suggestions and rejected attempts
        contribute nothing. Apply sender and recipient together when given.
        With after, start just past that payment in acceptance order, regardless
        of its date or who sent it. An unknown payment or member fails the check
        even when expecting zero.

        >>> from casebook import member, payment
        >>> jo = member("Jo", id=2)
        >>> check = group.has_payment_count(2, sender=jo, after=payment("deposit"))
        >>> check.count
        2
        """
        return checks.PaymentCountEquals(count, sender, recipient, after)

    def has_payment_total(
        self,
        amount: Money,
        *,
        sender: Member | None = None,
        recipient: Member | None = None,
        after: Payment | None = None,
    ) -> checks.PaymentTotalEquals:
        """Require the gross amount of accepted payments in the selected Circle.

        Use the same filters and acceptance order as has_payment_count().
        A $60 payment and its $60 return total $120. An empty selection
        totals zero. An unknown payment or member fails the check.

        >>> from casebook import dollars
        >>> group.has_payment_total(dollars(120)).amount.cents
        12000
        """
        if amount.cents < 0:
            raise ValueError("A gross payment total cannot be negative.")
        return checks.PaymentTotalEquals(amount, sender, recipient, after)

    def rejects(self, attempt: RecordedAction, *, because: str) -> checks.Rejects:
        """Require the group to reject this action with the exact rule message given by
        because.

        The runner tries the same action it would try for a normal action step. A
        matching rule violation passes the check. Acceptance or a different reason
        fails it. In every case the group keeps its prior state. Python errors in the
        story propagate with their usual traceback.
        """
        return checks.Rejects(attempt, because)


group = CurrentGroup()
"""The current Circle, as in expect(group.everyone_is_settled())."""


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
    expect(group.suggests(...)) in the expected order.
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
    """A reference to a particular version of a named split. A correction must match both
    this split and the dated definition.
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
        return Draft(CorrectTerms(definition=self, weights=frozendict(weights)))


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

    def has_shares(self, shares: Mapping[Member, Money]) -> checks.SharesEqual:
        """Require the expense's full breakdown to match these amounts. Include every
        participant, even one whose share rounds to zero.
        """
        return checks.SharesEqual(self, frozendict(shares))

    def has_contributions(self, amounts: Mapping[Member, Money]) -> checks.ContributionsEqual:
        """Require the exact amount each payer paid the merchant for this expense."""
        return checks.ContributionsEqual(self, frozendict(amounts))

    def uses_definition(self, definition: DatedDefinition) -> checks.UsesDefinition:
        """Require both the named split and its dated definition to match the expense."""
        return checks.UsesDefinition(self, definition)


def expense(id: str) -> ExpenseRef:
    """Refer to an expense by its ID in the selected group. The same reference works in
    actions and in expect().
    """
    return ExpenseRef(id)


@dataclass(frozen=True)
class Payment:
    """A reference to one recorded transfer in the selected group. Use expect() to check
    its amount, payment date, or recorder. A recorder check can include the recording
    instant.
    """

    id: str

    def has_amount(self, amount: Money) -> checks.PaymentAmount:
        """Require this payment to have the stated amount. The check reads the recorded
        transfer independently of the group's current balance.
        """
        return checks.PaymentAmount(self, amount)

    def was_paid_on(self, day: CalendarDate) -> checks.PaymentDate:
        """Require the payment to have taken place on the given calendar date. The
        day comes from the payment entry.
        """
        return checks.PaymentDate(self, day)

    @overload
    def was_recorded_by(self, person: Member, *, at: None = None) -> checks.PaymentRecorder: ...

    @overload
    def was_recorded_by(self, person: Member, *, at: Instant) -> checks.PaymentRecording: ...

    def was_recorded_by(
        self, person: Member, *, at: Instant | None = None
    ) -> checks.PaymentRecorder | checks.PaymentRecording:
        """Require this member to have recorded the payment.

        Omit at or pass None to check only the recorder. Supply an instant
        to check both facts in one verdict. Different UTC offsets can
        describe the same instant.

        >>> from casebook import instant, member, payment
        >>> jo, rent = member("Jo", id=1), payment("rent")
        >>> rent.was_recorded_by(jo) == rent.was_recorded_by(jo, at=None)
        True
        >>> check = rent.was_recorded_by(jo, at=instant("2026-10-01 10:00-07:00"))
        >>> check.at == instant("2026-10-01 17:00Z")
        True
        """
        if at is None:
            return checks.PaymentRecorder(self, person)
        return checks.PaymentRecording(self, person, at)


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

    definition: DatedDefinition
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

    def focus_on(self, member: Member, *, note: str | None = None) -> ActionStep:
        """Open the replay at this attempt from the member's perspective."""
        from .steps import ActionStep

        return ActionStep(self).focus_on(member, note=note)

    def with_note(self, text: str) -> ActionStep:
        """Attach an explanation to this attempt without selecting a focus."""
        from .steps import ActionStep

        return ActionStep(self).with_note(text)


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
