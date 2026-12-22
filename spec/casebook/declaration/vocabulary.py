"""Declare actions and checks using the vocabulary of a Circle.

    Expression                            Meaning
    jo.pays_for(...)                      Jo covers a merchant charge in full.
    jo.pays(maya, ...)                    Jo makes a payment to Maya.
    maya.forgives(jo, ...)                Maya forgives a fixed amount of Jo's debt.
    suggested_payment(jo, maya, ...)      A suggested payment for group.suggests().
    payment("rent")                       A reference to a payment for checks.

The first three expressions return drafts. Add the recorder and recording
instant with recorded_by() before yielding them.

The selected Circle gives member and entry IDs their meaning. A story
can reuse the same references across Circles with independent ledgers.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import overload

from tabacus_rules.dates import CalendarDate, Instant
from tabacus_rules.ids import DefinitionId, SplitId
from tabacus_rules.payments import PaymentKind

from . import expectations as checks
from .actions import Charge, CorrectExpense, CorrectTerms, DefineTerms, Draft, Pay, RecordedAction
from .amounts import Money, cents


def _positive(amount: Money) -> int:
    if amount.cents <= 0:
        raise ValueError(
            "owes() and can_collect() require a positive amount. Use is_settled() for a zero balance."
        )
    return amount.cents


@dataclass(frozen=True)
class Member:
    """A member reference whose equality and hash depend only on the ID.

    The name is for display. The selected Circle determines whose
    balance or entry the ID refers to.
    """

    id: int
    name: str = field(compare=False)

    def pays(
        self,
        recipient: Member,
        amount: Money,
        *,
        on: CalendarDate,
        id: str,
        note: str | None = None,
    ) -> Draft:
        """Declare the amount these members count as paid in this Circle.

        If Jo hands Maya $20 and only $18 counts toward the Circle,
        pass dollars(18). Use on for the transfer or agreement date
        and note for the member's optional explanation.
        """
        return Draft(Pay(id, self, recipient, amount, on, note=note))

    def forgives(
        self,
        debtor: Member,
        amount: Money,
        *,
        on: CalendarDate,
        id: str,
        note: str | None = None,
    ) -> Draft:
        """Forgive a fixed amount of another member's debt on the specified date.

        The member giving up credit chooses the amount. The payment runs
        from the debtor to that member. Any Circle member can record the
        decision with recorded_by().
        """
        return Draft(Pay(id, debtor, self, amount, on, kind=PaymentKind.FORGIVENESS, note=note))

    def pays_for(self, id: str, amount: Money, *, on: CalendarDate, split: ExpenseSplit) -> Draft:
        """Declare an expense paid in full by this member, who may have no share."""
        return expense(id).charge(amount, on=on, contributions=self, split=split)

    def owes(self, amount: Money) -> checks.BalanceEquals:
        """Check the exact debt using a positive amount. Use is_settled() for zero."""
        return checks.BalanceEquals(self, cents(-_positive(amount)))

    def can_collect(self, amount: Money) -> checks.BalanceEquals:
        """Check the exact credit using a positive amount. Use is_settled() for zero."""
        return checks.BalanceEquals(self, cents(_positive(amount)))

    def is_settled(self) -> checks.BalanceEquals:
        """Require this member's balance to be zero, regardless of other members' balances."""
        return checks.BalanceEquals(self, cents(0))


def member(name: str, *, id: int) -> Member:
    """Refer to a member by group-member ID and supply their display name."""
    return Member(id, name)


@dataclass(frozen=True)
class CircleSpec:
    """A Circle's name and founding members before any fixture actions."""

    name: str
    members: tuple[Member, ...]


def circle(name: str, *, members: Sequence[Member]) -> CircleSpec:
    """Copy the founding members into a Circle declaration. Duplicate IDs raise ValueError."""
    if len(set(members)) != len(members):
        raise ValueError("Each founding member needs a distinct group-member ID.")
    return CircleSpec(name, tuple(members))


class CurrentGroup:
    """Check the Circle selected by the story or by in_group(key)."""

    def has_balances(self, balances: Mapping[Member, Money]) -> checks.BalancesEqual:
        """Check every member's signed balance, including settled members.

        Positive means the member can collect, negative means they owe
        and zero means they are settled.
        """
        return checks.BalancesEqual(frozendict(balances))

    def everyone_is_settled(self) -> checks.EveryoneSettled:
        """Require every balance to be zero. Offsetting balances still fail this check."""
        return checks.EveryoneSettled()

    def suggests(self, *suggestions: SuggestedPayment) -> checks.SuggestionsEqual:
        """Check the complete settlement plan in order. Pass no suggestions for an empty plan."""
        return checks.SuggestionsEqual(suggestions)

    def has_history(self, *edits: RecordedAction) -> checks.HistoryEquals:
        """Check the entire edit history in acceptance order, including fixture edits.

        Compare each normalized action, recorder and UTC recording instant.
        An invalid expected amount or weight fails the check with its reason
        in the trace. Pass no edits to require an empty history.
        """
        return checks.HistoryEquals(edits)

    def has_edit_count(self, count: int) -> checks.EditCountEquals:
        """Check the number of committed edits, including setup. Supply a nonnegative integer."""
        return checks.EditCountEquals(count)

    def has_payment_count(
        self,
        count: int,
        *,
        sender: Member | None = None,
        recipient: Member | None = None,
        after: Payment | None = None,
    ) -> checks.PaymentCountEquals:
        """Check the number of recorded payments, including fixture payments.

        Supply a nonnegative integer. With after, start just past the
        named payment in acceptance order, regardless of payment dates.
        Then apply any sender and recipient filters together. An unknown
        member or boundary payment fails the check even when expecting zero.

        >>> from casebook import member, payment
        >>> jo = member("Jo", id=2)
        >>> check = group.has_payment_count(2, sender=jo, after=payment("deposit"))
        >>> check.count, check.sender == jo, check.after.id
        (2, True, 'deposit')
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
        """Check the gross total of applied amounts for the selected payments.

        Include forgiven amounts. A $60 payment and its $60 return total $120.
        Use the same filters as has_payment_count(). An empty selection
        totals zero. An unknown member or boundary payment fails the check.

        >>> from casebook import dollars
        >>> group.has_payment_total(dollars(120)).amount.cents
        12000
        >>> group.has_payment_total(dollars(-60))
        Traceback (most recent call last):
        ...
        ValueError: A gross payment total cannot be negative.
        """
        if amount.cents < 0:
            raise ValueError("A gross payment total cannot be negative.")
        return checks.PaymentTotalEquals(amount, sender, recipient, after)


group = CurrentGroup()
"""The current Circle, as in expect(group.everyone_is_settled())."""


@dataclass(frozen=True)
class SuggestedPayment:
    """One suggested payment. A suggestion leaves the ledger unchanged."""

    sender: Member
    recipient: Member
    amount: Money


def suggested_payment(sender: Member, recipient: Member, amount: Money) -> SuggestedPayment:
    """Describe one expected payment in the ordered plan passed to group.suggests()."""
    return SuggestedPayment(sender, recipient, amount)


type ShareWeights = frozendict[Member, int]
"""Relative weights. Weight 2 gives twice the unrounded share of weight 1."""

type AmountsByMember = frozendict[Member, Money]
"""Contributions, allocated shares or signed balances keyed by member."""


def equal_shares(*people: Member) -> ShareWeights:
    """Give each listed member weight 1. Rounding can still produce unequal cent amounts.

    >>> from casebook import equal_shares, member
    >>> jo, maya = member("Jo", id=1), member("Maya", id=2)
    >>> equal_shares(maya, jo) == {jo: 1, maya: 1}
    True
    """
    return frozendict.fromkeys(people, 1)


@dataclass(frozen=True)
class ExactShares:
    """Fixed amounts declared for a single expense. The rules validate them at execution."""

    amounts: AmountsByMember


def exact_shares(amounts: Mapping[Member, Money]) -> ExactShares:
    """Capture each participant's amount, including any explicit zero shares.

    A change in cost requires revised amounts in the same correction.
    """
    return ExactShares(frozendict(amounts))


@dataclass(frozen=True)
class NamedSplit:
    """A reusable split whose applicable definition depends on the expense date."""

    id: SplitId

    def definition(self, id: str) -> DatedDefinition:
        """Select a definition by ID for starts_on(), correct_to() or uses_definition()."""
        return DatedDefinition(split_id=self.id, id=DefinitionId(id))


def named_split(id: str) -> NamedSplit:
    """Refer to a named split by ID in the selected Circle."""
    return NamedSplit(id=SplitId(id))


@dataclass(frozen=True)
class DatedDefinition:
    """A definition identified by both the named split ID and the definition ID."""

    split_id: SplitId
    id: DefinitionId

    def starts_on(self, day: CalendarDate, *, weights: Mapping[Member, int]) -> Draft:
        """Declare all participants and weights effective from the start of the given day."""
        return Draft(DefineTerms(definition=self, on=day, weights=frozendict(weights)))

    def correct_to(self, weights: Mapping[Member, int]) -> Draft:
        """Replace the participants and weights while preserving the effective date.

        Once accepted, the correction also affects existing expenses
        that use this definition.
        """
        return Draft(CorrectTerms(definition=self, weights=frozendict(weights)))


type ExpenseSplit = NamedSplit | Mapping[Member, int] | ExactShares
"""An expense can use a named split, one-off weights or exact_shares()."""

type SplitAgreement = NamedSplit | ShareWeights | ExactShares
"""The immutable agreement captured when declaring or correcting an expense."""

type ExpenseContributions = Member | Mapping[Member, Money]
"""One member covering the full cost or a signed amount for each contributor."""

type Contributions = Member | AmountsByMember
"""A sole contributor or the immutable signed amounts captured in an action."""


def _contributions(contributions: ExpenseContributions) -> Contributions:
    return contributions if isinstance(contributions, Member) else frozendict(contributions)


def _agreement(split: ExpenseSplit) -> SplitAgreement:
    return frozendict(split) if isinstance(split, Mapping) else split


@dataclass(frozen=True)
class ExpenseRef:
    """Use the same expense reference to declare a charge, correct it and check its allocation."""

    id: str

    def charge(
        self,
        amount: Money,
        *,
        on: CalendarDate,
        contributions: ExpenseContributions,
        split: ExpenseSplit,
    ) -> Draft:
        """Declare the final cost, who contributed and how participants share it.

        Casebook captures signed contributions and one-off splits at declaration.
        For a named split, the expense date (on) selects the definition
        at execution.
        """
        return Draft(Charge(self, amount, on, _contributions(contributions), _agreement(split)))

    def correct(
        self,
        amount: Money,
        *,
        contributions: ExpenseContributions | None = None,
        split: ExpenseSplit | None = None,
    ) -> Draft:
        """Revise the cost, contributions or split while keeping the expense date.

        Omit contributions or split to keep the corresponding agreement.
        A sole contributor automatically covers a revised cost. Otherwise
        include all revised amounts, even negative ones. Exact shares
        must total the new cost. A named split uses the original date.
        """
        amounts = None if contributions is None else _contributions(contributions)
        agreement = None if split is None else _agreement(split)
        return Draft(CorrectExpense(self, amount, amounts, agreement))

    def has_shares(self, shares: Mapping[Member, Money]) -> checks.SharesEqual:
        """Check all participants' shares, including any that are zero cents."""
        return checks.SharesEqual(self, frozendict(shares))

    def has_contributions(self, amounts: Mapping[Member, Money]) -> checks.ContributionsEqual:
        """Check all recorded contributions, including negative and zero amounts."""
        return checks.ContributionsEqual(self, frozendict(amounts))

    def uses_definition(self, definition: DatedDefinition) -> checks.UsesDefinition:
        """Require both the named split and its dated definition to match the expense."""
        return checks.UsesDefinition(self, definition)


def expense(id: str) -> ExpenseRef:
    """Refer to an expense by ID in the selected Circle."""
    return ExpenseRef(id)


@dataclass(frozen=True)
class Payment:
    """A reference to a payment for checking its terms or recording details."""

    id: str

    def has_amount(self, amount: Money) -> checks.PaymentAmount:
        """Check the recorded applied amount, independent of the current balance."""
        return checks.PaymentAmount(self, amount)

    def has_kind(self, kind: PaymentKind) -> checks.PaymentKindEquals:
        """Check whether the payment is ordinary or records forgiveness."""
        return checks.PaymentKindEquals(self, kind)

    def has_note(self, note: str | None) -> checks.PaymentNote:
        """Check the member's exact payment note. Pass None to require no note."""
        return checks.PaymentNote(self, note)

    def was_paid_on(self, day: CalendarDate) -> checks.PaymentDate:
        """Check the date of the transfer, agreement or forgiveness, even if recorded later."""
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
    """Refer to a payment by ID. The check looks it up in the selected Circle at execution."""
    return Payment(id)
