"""Preserve the evidence from one execution of a Casebook story.

    RunResult
    ├── initial                 Founding snapshots by Circle
    ├── steps                   Fixture and scenario steps
    │   ├── AttemptResult       Action, response and resulting state
    │   └── CheckResult         Expected and observed values
    ├── attempts                Original attempts in execution order
    ├── focus                   Optional marked attempt
    └── final                   Last snapshot of each Circle

RunResult.steps records every attempt and check the runner reached.
Snapshot.history contains only edits committed to that Circle.

Each committed edit preserves a new immutable Circle state. Casebook
calculates its snapshot on first access. Checks, rejections and
discarded trials share the same snapshot as the preceding state.

Reporting, research and visualization inspect the same recorded
objects without executing the story again.
"""

from dataclasses import dataclass
from functools import cached_property
from typing import Literal, Protocol

from tabacus_rules.dates import CalendarDate, Instant
from tabacus_rules.payments import PaymentKind

from .declaration import expectations as s
from .declaration.actions import Charge, DefineTerms, Pay, RecordedAction
from .declaration.amounts import Money
from .declaration.vocabulary import (
    AmountsByMember,
    DatedDefinition,
    ExactShares,
    ExpenseRef,
    Member,
    Payment,
    ShareWeights,
    SuggestedPayment,
)


@dataclass(frozen=True)
class Recording:
    """Who recorded an accepted payment and when they recorded it."""

    member: Member
    at: Instant
    """The instant the member recorded the payment, normalized to UTC."""


@dataclass(frozen=True)
class PaymentFacts:
    """A recorded payment as it appears in one snapshot.

    The recorder can differ from both parties. Correcting an expense can change
    their balances while the payment keeps its recorded amount.
    """

    sender: Member
    recipient: Member
    amount: Money
    day: CalendarDate
    """The day the transfer took place, the agreement took effect or the debt was forgiven."""

    recording: Recording
    kind: PaymentKind
    note: str | None


@dataclass(frozen=True)
class ExpenseFacts:
    """One expense's final cost, contributions, and allocated shares.

    The split determines the shares. Both the signed contributions and
    the allocated shares add up to the final cost.
    """

    cost: Money
    day: CalendarDate
    contributions: AmountsByMember
    """Each member's signed contribution, including any recorded zero."""

    split: DatedDefinition | ShareWeights | ExactShares
    """The dated definition or the one-off agreement, including its split method."""

    shares: AmountsByMember
    """The amount each participant is responsible for."""

    @property
    def definition(self) -> DatedDefinition | None:
        """The named split and effective definition, or None for a one-off expense."""
        return self.split if isinstance(self.split, DatedDefinition) else None


type Suggestions = tuple[SuggestedPayment, ...]
"""The Circle's suggested payments in display order. An empty tuple means no payments are due."""

type History = tuple[RecordedAction, ...]
"""All edits accepted by the Circle, in acceptance order."""


@dataclass(frozen=True)
class Snapshot:
    """One Circle's ledger at a particular moment in a run.

    Expenses and split definitions reflect corrections accepted by
    this point. History preserves the sequence of edits that produced
    them. Later edits leave this snapshot unchanged.

    Member, expense and payment IDs are local to the Circle.
    """

    name: str
    balances: AmountsByMember
    """Every member's balance. Positive means they can collect, negative means they owe,
    and zero means they are settled in this group.
    """

    definitions: tuple[DefineTerms, ...]
    """Current terms of every dated definition, including corrections."""

    expenses: frozendict[str, ExpenseFacts]
    """Current costs and allocations, keyed by expense ID."""

    suggestions: Suggestions
    history: History

    def suggestions_for(self, member: Member) -> Suggestions:
        """Return the member's incoming and outgoing suggestions in recorded order."""
        return tuple(t for t in self.suggestions if member in (t.sender, t.recipient))

    @cached_property
    def payments(self) -> frozendict[str, PaymentFacts]:
        """Look up accepted payments by ID, in the order the Circle recorded them.

        Each payment and its recording details come from the same recorded change.
        Later expense corrections leave those entries intact.
        """
        payments = {}
        for edit in self.history:
            match edit.action:
                case Pay() as payment:
                    payments[payment.id] = PaymentFacts(
                        payment.sender,
                        payment.recipient,
                        payment.amount,
                        payment.on,
                        Recording(edit.recorder, edit.at),
                        kind=payment.kind,
                        note=payment.note,
                    )
        return frozendict(payments)


@dataclass(frozen=True)
class Accepted:
    """Tabacus accepted the attempted action. edit is the normalized edit from the
    candidate ledger. The step's verdict determines whether that ledger becomes the
    group's next state.
    """

    edit: RecordedAction


@dataclass(frozen=True)
class Rejected:
    """Tabacus refused the attempted action. reason is the rule violation's message. An
    expected rejection compares this message with the reason in the declaration.
    """

    reason: str


@dataclass(frozen=True)
class Missing:
    """The referenced member, expense, or payment could not be found in the selected
    snapshot. This is distinct from finding a record whose field legitimately
    contains None.
    """

    subject: str


@dataclass(frozen=True)
class UnrecordableEdit:
    """An expected change that the financial rules could never accept."""

    edit: RecordedAction
    reason: str


type ExpectedHistory = tuple[RecordedAction | UnrecordableEdit, ...]
"""The edits a story expects, preserving the reason for any invalid entry."""

type Fact = (
    Money
    | PaymentKind
    | str
    | Member
    | Recording
    | DatedDefinition
    | CalendarDate
    | int
    | None
    | AmountsByMember
    | Suggestions
    | ExpectedHistory
)
"""A value a check can compare. A payment note or named split definition can be None."""


@dataclass(frozen=True)
class Location:
    """Where an executed step came from within a fixture or scenario."""

    story_id: str
    """The ID of the fixture or scenario that supplied this step."""

    phase: Literal["fixture", "scenario"]
    number: int
    """Starts at one for each execution of the fixture or scenario."""

    group_key: str | None
    """The local group key, or None for a single unkeyed start."""


class _SnapshotSource(Protocol):
    """One immutable Circle state, shared by all steps that observe it."""

    @property
    def snapshot(self) -> Snapshot:
        """Calculate the snapshot on first access and reuse it thereafter."""
        ...


@dataclass(frozen=True)
class AttemptResult:
    """An attempted action, the Circle's response and the resulting ledger.

        Attempt                         Accepted   Committed   Passed
        Ordinary success                   Yes        Yes        Yes
        Unexpected rejection               No         No         No
        Expected rejection                 No         No         Yes
        Wrong rejection reason             No         No         No
        Unexpected trial acceptance        Yes        No         No

    An expected rejection is a trial. Even when the Circle accepts
    the proposed edit, the runner discards its effects.
    """

    location: Location
    step: RecordedAction | s.Rejects
    observation: Accepted | Rejected
    _before: _SnapshotSource
    _after: _SnapshotSource
    focus_member: Member | None = None
    """The member whose perspective opens this story, set on at most one attempt."""

    commentary: str | None = None
    """The author's explanation of this attempt. It has no effect on the verdict."""

    @property
    def before(self) -> Snapshot:
        """The Circle's snapshot just before this attempt."""
        return self._before.snapshot

    @property
    def after(self) -> Snapshot:
        """The resulting snapshot, identical to before when the attempt did not commit."""
        return self._after.snapshot

    @property
    def committed(self) -> bool:
        """Whether the ledger advanced, without calculating either snapshot."""
        return self._after is not self._before

    @property
    def edit(self) -> RecordedAction:
        """Return the normalized edit on acceptance or the original proposal on rejection.

        An accepted trial also has a normalized edit. Check committed
        to determine whether it entered the ledger.
        """
        if isinstance(self.observation, Accepted):
            return self.observation.edit
        return self.step.attempt if isinstance(self.step, s.Rejects) else self.step

    @property
    def passed(self) -> bool:
        """An ordinary action must succeed. A rejection must match the exact expected reason."""
        match self.step, self.observation:
            case RecordedAction(), Accepted():
                return True
            case s.Rejects(because=expected), Rejected(actual):
                return expected == actual
            case _:
                return False


type _Lookup[C, T] = tuple[C, T, T | Missing]
"""A check whose member, expense, or payment may be missing."""

type Checked = (
    _Lookup[s.BalanceEquals | s.PaymentAmount | s.PaymentTotalEquals, Money]
    | _Lookup[s.SharesEqual | s.ContributionsEqual, AmountsByMember]
    | _Lookup[s.PaymentCountEquals, int]
    | _Lookup[s.PaymentDate, CalendarDate]
    | _Lookup[s.PaymentKindEquals, PaymentKind]
    | _Lookup[s.PaymentNote, str | None]
    | _Lookup[s.PaymentRecorder, Member]
    | _Lookup[s.PaymentRecording, Recording]
    | tuple[s.BalancesEqual | s.EveryoneSettled, AmountsByMember, AmountsByMember]
    | tuple[s.EditCountEquals, int, int]
    | tuple[s.SuggestionsEqual, Suggestions, Suggestions]
    | tuple[s.HistoryEquals, ExpectedHistory, History]
    | tuple[s.UsesDefinition, DatedDefinition, DatedDefinition | None | Missing]
)
"""The declared check, expected value, and actual value in that order.

The Circle always has balances, an edit history and suggestions, even when
empty. Only expected history can include an edit the Circle could never record.
"""


@dataclass(frozen=True)
class CheckResult:
    """One comparison against an unchanged snapshot.

    The declared check, expected value and observation travel together.
    A missing subject always fails the comparison.
    """

    location: Location
    checked: Checked
    before: Snapshot

    @property
    def step(self) -> s.Check:
        """The check as declared by the story."""
        return self.checked[0]

    @property
    def expected(self) -> Fact:
        """The value the story expects, with any expected changes normalized."""
        return self.checked[1]

    @property
    def actual(self) -> Fact | Missing:
        """Return the observed value, distinguishing absence from a valid None.

        A one-off expense has no named definition (None).
        An unknown expense, member or payment yields Missing.
        """
        return self.checked[2]

    @property
    def passed(self) -> bool:
        """True when the values match. A missing subject always fails the check."""
        return self.expected == self.actual

    @property
    def after(self) -> Snapshot:
        """A check leaves the Circle unchanged and reuses the same snapshot."""
        return self.before


type StepResult = AttemptResult | CheckResult
"""One executed attempt or check, in the order the runner reached it."""


type Groups = frozendict[str | None, Snapshot]
"""The read-only map from local group keys to their snapshots. A single unkeyed start uses the
key None.
"""


@dataclass(frozen=True)
class RunResult:
    """One execution, including fixture setup and the first failed step, if any.

    initial captures every Circle before fixture setup. final and
    at_focus() reconstruct their respective states from the recorded
    attempts, preserving the original snapshot objects.
    """

    story_id: str
    title: str
    initial: Groups
    steps: tuple[StepResult, ...]
    description: str | None = None

    @cached_property
    def attempts(self) -> tuple[AttemptResult, ...]:
        """Return the original attempts in execution order, including setup and rejections."""
        return tuple(step for step in self.steps if isinstance(step, AttemptResult))

    def recorded_step(
        self, reference: ExpenseRef | Payment, *, group: str | None = None
    ) -> AttemptResult:
        """Return the original attempt that recorded an expense or payment.

        Pass expense("lunch") or payment("rent"). Setup actions count.
        Corrections, rejected actions and rejection trials do not. Supply
        the local group key when several Circles recorded the same reference.

        Raise ValueError for an unknown group, missing record or ambiguous reference.
        """
        if group is not None and group not in self.initial:
            raise ValueError(f"Unknown group key {group!r} in {self.story_id}.")

        def records(step: RecordedAction | s.Rejects) -> bool:
            match step, reference:
                case RecordedAction(Pay(id=payment_id)), Payment():
                    return payment_id == reference.id
                case RecordedAction(Charge(expense=expense)), ExpenseRef():
                    return expense == reference
                case _:
                    return False

        found = None
        for attempt in self.attempts:
            if group is not None and attempt.location.group_key != group:
                continue
            if not attempt.passed or not records(attempt.step):
                continue
            if found is not None:
                raise ValueError(
                    f"{self.story_id} recorded {reference!r} in multiple Circles. "
                    "Specify a group key."
                )
            found = attempt

        if found is None:
            where = f" in group {group!r}" if group is not None else ""
            raise ValueError(f"{self.story_id} did not record {reference!r}{where}.")
        return found

    @property
    def focus(self) -> AttemptResult | None:
        """Return the marked attempt if the story reached it."""
        return next((step for step in self.attempts if step.focus_member is not None), None)

    def _states_through(self, stop: AttemptResult | None = None) -> Groups:
        """Find each Circle's last attempt before requesting any snapshots."""
        last: dict[str | None, AttemptResult] = {}
        for attempt in self.attempts:
            last[attempt.location.group_key] = attempt
            if attempt is stop:
                break
        states = dict(self.initial)
        for key, attempt in last.items():
            states[key] = attempt.after
        return frozendict(states)

    @cached_property
    def final(self) -> Groups:
        """Return each Circle's last recorded snapshot, including when setup failed.

        A Circle with no attempts keeps its founding snapshot. Reading the result
        never executes the story again.
        """
        return self._states_through()

    def at_focus(self) -> Groups:
        """Return every Circle just after the marked attempt, excluding later edits.

        Raise ValueError if the story has no focus or stopped before reaching it.
        """
        focus = self.focus
        if focus is None:
            raise ValueError(f"{self.story_id} did not reach a focus.")
        return self._states_through(focus)

    @property
    def passed(self) -> bool:
        """An empty run passes. Any failure is necessarily the last recorded step."""
        return not self.steps or self.steps[-1].passed
