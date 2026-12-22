"""Declare actions and checks using the vocabulary of a Circle.

    Expression                            Meaning
    jo.pays_for(...)                      Jo covers an expense in full.
    expense("dinner").costs(...)          Declare dinner's cost, contributions and split.
    jo.pays(maya, ...)                    Jo makes a payment to Maya.
    maya.forgives(jo, ...)                Maya forgives a fixed amount of Jo's debt.
    group.suggests(jo.pay(maya, ...))     Check that Tabacus suggests Jo pay Maya.
    payment("rent")                       A reference to a payment for checks.

The first four expressions return drafts. Add the recorder and recording
instant with recorded_by() before yielding them.

The selected Circle gives member and entry IDs their meaning. A story
can reuse the same references across Circles with independent ledgers.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import overload

from tabacus_rules.dates import CalendarDate, Instant
from tabacus_rules.ids import DefinitionId, SplitId
from tabacus_rules.payments import KEEP_NOTE, PaymentKind

from . import expectations as checks
from .actions import (
    Charge,
    CorrectExpense,
    CorrectPayment,
    CorrectTerms,
    DefineTerms,
    Delete,
    Draft,
    Pay,
    RecordedAction,
)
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

    def pay(self, recipient: Member, amount: Money) -> SuggestedPayment:
        """Describe one payment in the expected settlement plan.

        Use group.suggests(jo.pay(maya, amount)) to check a suggestion.
        Use jo.pays(maya, amount, on=..., id=...) to draft a payment.
        """
        return SuggestedPayment(self, recipient, amount)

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

        The payment runs from the debtor to the member giving up credit.
        Any Circle member can record the decision with recorded_by().
        At recording time, the amount cannot exceed either the debtor's
        debt or the forgiving member's available credit.
        """
        return Draft(Pay(id, debtor, self, amount, on, kind=PaymentKind.FORGIVENESS, note=note))

    def pays_for(self, id: str, amount: Money, *, on: CalendarDate, split: ExpenseSplit) -> Draft:
        """Declare an expense paid in full by this member, who may have no share."""
        return expense(id).costs(amount, on=on, contributions=self, split=split)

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

    def suggests(
        self, first: SuggestedPayment, /, *others: SuggestedPayment
    ) -> checks.SuggestionsEqual:
        """Check the complete settlement plan in member order.

        Members may make the suggested payments in any order.
        Use suggests_no_payments() to require an empty plan.
        """
        return checks.SuggestionsEqual((first, *others))

    def suggests_no_payments(self) -> checks.SuggestionsEqual:
        """Require an empty settlement plan for the whole Circle."""
        return checks.SuggestionsEqual(())

    def has_history(
        self, first: RecordedAction, /, *others: RecordedAction
    ) -> checks.HistoryEquals:
        """Check the entire edit history in acceptance order, including fixture edits.

        Compare each normalized action, recorder and UTC recording instant.
        An invalid expected amount or weight fails the check with its reason
        in the trace. Use has_empty_history() to require an empty history.
        """
        return checks.HistoryEquals((first, *others))

    def has_empty_history(self) -> checks.HistoryEquals:
        """Require no accepted edits, including during fixture setup."""
        return checks.HistoryEquals(())

    def has_edit_count(self, count: int) -> checks.EditCountEquals:
        """Check the number of committed edits, including setup. Supply a nonnegative integer."""
        return checks.EditCountEquals(count)

    def has_payment_count(
        self,
        count: int,
        *,
        sender: Member | None = None,
        recipient: Member | None = None,
        recorded_after: Payment | None = None,
    ) -> checks.PaymentCountEquals:
        """Count current payments, including fixture payments. Deleted payments are excluded.

        Supply a nonnegative integer. Use recorded_after to select only
        payments first recorded after the named payment, regardless of
        payment dates or later corrections. Then apply any sender and
        recipient filters together. An unknown member or an unknown or
        deleted payment fails the check even when expecting zero.

        >>> from casebook import member, payment
        >>> jo = member("Jo", id=2)
        >>> check = group.has_payment_count(2, sender=jo, recorded_after=payment("deposit"))
        >>> check.count, check.sender == jo, check.recorded_after.id
        (2, True, 'deposit')
        """
        return checks.PaymentCountEquals(count, sender, recipient, recorded_after)

    def payments_total(
        self,
        amount: Money,
        *,
        sender: Member | None = None,
        recipient: Member | None = None,
        recorded_after: Payment | None = None,
    ) -> checks.PaymentTotalEquals:
        """Check the gross total of applied amounts for the selected payments.

        Include forgiven amounts. A $60 payment and its $60 return total $120.
        Use the same filters as has_payment_count(). An empty selection
        totals zero. An unknown member or boundary payment fails the check.

        >>> from casebook import dollars
        >>> group.payments_total(dollars(120)).amount.cents
        12000
        >>> group.payments_total(dollars(-60))
        Traceback (most recent call last):
        ...
        ValueError: A gross payment total cannot be negative.
        """
        if amount.cents < 0:
            raise ValueError("A gross payment total cannot be negative.")
        return checks.PaymentTotalEquals(amount, sender, recipient, recorded_after)


group = CurrentGroup()
"""The current Circle, as in expect(group.everyone_is_settled())."""


@dataclass(frozen=True)
class SuggestedPayment:
    """One suggested payment. A suggestion leaves the ledger unchanged."""

    sender: Member
    recipient: Member
    amount: Money


type ShareWeights = frozendict[Member, int]
"""Relative weights. Weight 2 gives twice the unrounded share of weight 1."""

type AmountsByMember = frozendict[Member, Money]
"""Contributions, allocated shares or signed balances keyed by member."""


def equal_weights(*people: Member) -> ShareWeights:
    """Give each listed member weight 1. Rounding can still produce unequal cent amounts.

    >>> from casebook import equal_weights, member
    >>> jo, maya = member("Jo", id=1), member("Maya", id=2)
    >>> equal_weights(maya, jo) == {jo: 1, maya: 1}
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
        """Select a definition by ID for recording, correction, deletion or checks."""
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

    def correct(
        self, *, on: CalendarDate | None = None, weights: Mapping[Member, int] | None = None
    ) -> Draft:
        """Change the effective date with on, replace the weights, or do both in one edit."""
        return Draft(CorrectTerms(self, None if weights is None else frozendict(weights), on))

    def delete(self) -> Draft:
        """Remove this definition if the remaining agreements cover every current expense."""
        return Draft(Delete(self))

    def is_deleted(self) -> checks.Deleted:
        """Require a recorded deletion and absence from the current agreements."""
        return checks.Deleted(self)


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
    """Use one reference to declare an expense, correct it and check its allocation."""

    id: str

    def costs(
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
        final_cost: Money | None = None,
        *,
        on: CalendarDate | None = None,
        contributions: ExpenseContributions | None = None,
        split: ExpenseSplit | None = None,
    ) -> Draft:
        """Revise one or more fields. Omitted fields keep their current values.

        Use correct(on=day(...)) to move the expense. A named split uses the
        definition in effect on the new date. Supply a replacement split in
        the same correction if the original agreement is unavailable.

        A sole contributor automatically covers a revised cost. Otherwise
        include all revised amounts, even negative ones. Exact shares
        must total the new cost.
        """
        amounts = None if contributions is None else _contributions(contributions)
        agreement = None if split is None else _agreement(split)
        return Draft(CorrectExpense(self, final_cost, amounts, agreement, on=on))

    def delete(self) -> Draft:
        """Remove the expense without removing payments."""
        return Draft(Delete(self))

    def is_deleted(self) -> checks.Deleted:
        """Require a recorded deletion and absence from current expenses."""
        return checks.Deleted(self)

    def is_dated(self, day: CalendarDate) -> checks.ExpenseDate:
        """Check the expense's current calendar date, including any corrections."""
        return checks.ExpenseDate(self, day)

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
    """Refer to a payment for corrections, deletion or checks of current terms."""

    id: str

    def correct(
        self,
        applied_amount: Money | None = None,
        *,
        sender: Member | None = None,
        recipient: Member | None = None,
        on: CalendarDate | None = None,
        kind: PaymentKind | None = None,
        note: str | None | KEEP_NOTE = KEEP_NOTE,
    ) -> Draft:
        """Correct the applied amount or other payment fields in one edit.

        Omit note to keep the member's note or pass None to clear it.
        The original recorder and order are preserved. Changing only the
        date or note leaves accepted forgiveness intact.
        """
        return Draft(
            CorrectPayment(
                self,
                applied_amount,
                sender=sender,
                recipient=recipient,
                on=on,
                kind=kind,
                note=note,
            )
        )

    def delete(self) -> Draft:
        """Remove this payment from balances, counts and totals."""
        return Draft(Delete(self))

    def is_deleted(self) -> checks.Deleted:
        """Require a recorded deletion and absence from current payments."""
        return checks.Deleted(self)

    def has_applied_amount(self, amount: Money) -> checks.PaymentAmount:
        """Check the amount currently applied to the Circle, independent of the balance."""
        return checks.PaymentAmount(self, amount)

    def is_ordinary(self) -> checks.PaymentKindEquals:
        """Require an ordinary payment, including an agreement to settle without a transfer."""
        return checks.PaymentKindEquals(self, PaymentKind.ORDINARY)

    def records_forgiveness(self) -> checks.PaymentKindEquals:
        """Require a payment marked as debt forgiveness."""
        return checks.PaymentKindEquals(self, PaymentKind.FORGIVENESS)

    def has_note(self, note: str | None) -> checks.PaymentNote:
        """Check the member's exact payment note. Pass None to require no note."""
        return checks.PaymentNote(self, note)

    def is_dated(self, day: CalendarDate) -> checks.PaymentDate:
        """Check the current date of the transfer, agreement or forgiveness.

        Use was_recorded_by(..., at=...) to check when it was originally recorded.
        """
        return checks.PaymentDate(self, day)

    @overload
    def was_recorded_by(self, person: Member, *, at: None = None) -> checks.PaymentRecorder: ...

    @overload
    def was_recorded_by(self, person: Member, *, at: Instant) -> checks.PaymentRecording: ...

    def was_recorded_by(
        self, person: Member, *, at: Instant | None = None
    ) -> checks.PaymentRecorder | checks.PaymentRecording:
        """Require this member to have originally recorded the payment.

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
