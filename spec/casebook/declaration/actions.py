"""Build declarations for actions that a Casebook story can attempt.

    jo.pays(...) ──► Draft
                       │ recorded_by(...)
                       ▼
                 RecordedAction
                       ├── expect(...) ────────────┐
                       ├── expect_rejection(...) ──┤
                       ├── focus_on(...) ──────────┤
                       └── with_commentary(...) ───┤
                                                   ▼
                                               ActionStep

A scenario can yield a RecordedAction directly or use an ActionStep
to attach checks, an expected rejection, a focus or commentary.

Each operation returns a new declaration. Reusing an earlier
declaration preserves its original checks and annotations.
The runner attempts the action when the scenario yields it.
"""

from dataclasses import KW_ONLY, dataclass, replace

from tabacus_rules.dates import CalendarDate, Instant
from tabacus_rules.payments import KEEP_NOTE, PaymentKind

from .amounts import Money
from .expectations import Check, Rejects
lazy from .vocabulary import (
    Contributions,
    DatedDefinition,
    ExpenseRef,
    Member,
    Payment,
    ShareWeights,
    SplitAgreement,
)


@dataclass(frozen=True)
class Pay:
    """An ordinary payment or debt forgiveness in this Circle.

    The payment date is independent of when the payment is recorded.
    The member's note belongs to the payment. ActionStep.commentary belongs
    to the story that illustrates it.
    """

    id: str
    sender: Member
    recipient: Member
    amount: Money
    on: CalendarDate
    _: KW_ONLY
    kind: PaymentKind = PaymentKind.ORDINARY
    note: str | None = None


@dataclass(frozen=True)
class CorrectPayment:
    """Omit a field to keep its current value. A note of None clears the note."""

    payment: Payment
    amount: Money | None = None
    _: KW_ONLY
    sender: Member | None = None
    recipient: Member | None = None
    on: CalendarDate | None = None
    kind: PaymentKind | None = None
    note: str | None | KEEP_NOTE = KEEP_NOTE


@dataclass(frozen=True)
class DefineTerms:
    """A named split's participants and weights from an effective date."""

    definition: DatedDefinition
    on: CalendarDate
    weights: ShareWeights


@dataclass(frozen=True)
class CorrectTerms:
    """Revise weights, effective date, or both while preserving the definition ID."""

    definition: DatedDefinition
    weights: ShareWeights | None = None
    on: CalendarDate | None = None


@dataclass(frozen=True)
class Charge:
    """A new expense with signed contributions and a split agreement.

    The expense date determines which definition of a named split applies.
    """

    expense: ExpenseRef
    amount: Money
    on: CalendarDate
    contributions: Contributions
    split: SplitAgreement


@dataclass(frozen=True)
class CorrectExpense:
    """Revise the supplied fields of an existing expense in a single edit."""

    expense: ExpenseRef
    amount: Money | None = None
    contributions: Contributions | None = None
    split: SplitAgreement | None = None
    on: CalendarDate | None = None


@dataclass(frozen=True)
class Delete:
    """Remove one entry from the current ledger and keep its history."""

    entry: ExpenseRef | Payment | DatedDefinition


type Action = Pay | CorrectPayment | DefineTerms | CorrectTerms | Charge | CorrectExpense | Delete
"""A proposed change to an expense, payment, or named split. A RecordedAction pairs it with its
recorder and recording instant.
"""


@dataclass(frozen=True)
class Draft:
    """A proposed action awaiting a recorder and recording instant."""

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
        """
        return RecordedAction(self.action, editor, at)


@dataclass(frozen=True)
class RecordedAction:
    """An action paired with its recorder and recording instant.

    In a story, this describes an action to attempt. In a snapshot's
    history, it represents a normalized edit committed to the Circle.
    """

    action: Action
    recorder: Member
    at: Instant

    def expect(self, first: Check, /, *others: Check) -> ActionStep:
        """Check the Circle after this action succeeds, leaving the original action intact.

        >>> from casebook import day, dollars, group, instant, member
        >>> jo, maya = member("Jo", id=1), member("Maya", id=2)
        >>> payment = jo.pays(maya, dollars(10), on=day("2026-09-12"), id="lunch")
        >>> entry = payment.recorded_by(jo, at=instant("2026-09-12 12:00Z"))
        >>> step = entry.expect(group.has_payment_count(1))
        >>> step.attempt is entry
        True
        """
        return ActionStep(self, (first, *others))

    def expect_rejection(self, *, because: str) -> ActionStep:
        """Try this action and require the exact rule message given by because.

        The Circle keeps its previous state even if the action unexpectedly
        succeeds. A different reason or an acceptance fails the attempt.
        Attached checks run on the preserved state only after a matching rejection.
        """
        return ActionStep(Rejects(self, because))

    def focus_on(self, member: Member, *, commentary: str | None = None) -> ActionStep:
        """Open the replay at this attempt from the member's perspective."""
        return ActionStep(self).focus_on(member, commentary=commentary)

    def with_commentary(self, text: str) -> ActionStep:
        """Attach story commentary to this attempt without selecting a focus."""
        return ActionStep(self).with_commentary(text)


@dataclass(frozen=True)
class ActionStep:
    """One attempt with optional checks, focus and commentary.

    Chaining expect() appends checks to the same attempt.

        entry.expect(a).expect(b)
        entry.expect(a, b)

    Both forms declare one attempt. If it passes, the runner checks a before b.
    After a matching rejection, the checks observe the original snapshot.

    Focus and commentary describe the attempt and have no effect
    on the ledger or verdict.
    """

    attempt: RecordedAction | Rejects
    checks: tuple[Check, ...] = ()
    focus_member: Member | None = None
    commentary: str | None = None

    def expect(self, first: Check, /, *others: Check) -> ActionStep:
        """Append checks, preserving earlier checks, focus and commentary."""
        return replace(self, checks=(*self.checks, first, *others))

    def focus_on(self, member: Member, *, commentary: str | None = None) -> ActionStep:
        """Mark this attempt for review from the member's perspective.

        Omitting commentary preserves any existing text. A second focus
        or an attempt to replace commentary raises ValueError.
        """
        if self.focus_member is not None:
            raise ValueError("A step may have only one focus.")
        focused = replace(self, focus_member=member)
        return focused if commentary is None else focused.with_commentary(commentary)

    def with_commentary(self, text: str) -> ActionStep:
        """Attach commentary while preserving the focus and checks.

        Blank text or a second attempt to add commentary raises ValueError.
        """
        if not text.strip():
            raise ValueError("Supply nonempty commentary.")
        if self.commentary is not None:
            raise ValueError("This step already has commentary.")
        return replace(self, commentary=text)
