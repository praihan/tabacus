"""Describe a proposed change, its recorder and the checks following one attempt."""

from dataclasses import dataclass, replace

lazy from tabacus_rules.dates import CalendarDate, Instant

from .expectations import Check, Rejects
lazy from .amounts import Money
lazy from .vocabulary import (
    DatedDefinition,
    ExpenseRef,
    Member,
    Payers,
    ShareWeights,
    SplitAgreement,
)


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

    def focus_on(self, member: Member, *, note: str | None = None) -> ActionStep:
        """Open the replay at this attempt from the member's perspective."""
        return ActionStep(self).focus_on(member, note=note)

    def with_note(self, text: str) -> ActionStep:
        """Attach an explanation to this attempt without selecting a focus."""
        return ActionStep(self).with_note(text)


@dataclass(frozen=True)
class ActionStep:
    """One attempted edit, optionally followed by checks on the resulting state."""

    attempt: RecordedAction | Rejects
    checks: tuple[Check, ...] = ()
    focus_member: Member | None = None
    commentary: str | None = None

    def expect(self, first: Check, /, *others: Check) -> ActionStep:
        """Append checks to this attempt, keeping its focus, note and earlier checks.

        The runner tries the action once. If the attempt passes, each check
        runs in order in the same Circle until the first failure. An expected
        rejection checks the preserved state.
        """
        return replace(self, checks=(*self.checks, first, *others))

    def focus_on(self, member: Member, *, note: str | None = None) -> ActionStep:
        """Select the member and attempt a replay opens on, keeping any existing note."""
        if self.focus_member is not None:
            raise ValueError("A step may have only one focus.")
        focused = replace(self, focus_member=member)
        return focused if note is None else focused.with_note(note)

    def with_note(self, text: str) -> ActionStep:
        """Explain the attempt without changing its checks or focus."""
        if not text.strip():
            raise ValueError("Supply a nonempty note.")
        if self.commentary is not None:
            raise ValueError("A step already has a note.")
        return replace(self, commentary=text)
