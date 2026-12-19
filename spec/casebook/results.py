"""Read-only facts shared by execution and reporting. Amounts are in the group's currency."""

from dataclasses import dataclass
from functools import cached_property
from typing import Literal

from tabacus_rules.dates import CalendarDate, Instant

from .declaration import expectations as s
from .declaration.actions import Charge, DefineTerms, Pay, RecordedAction
from .declaration.amounts import Money
from .declaration.vocabulary import (
    AmountsByMember,
    DatedDefinition,
    ExpenseRef,
    Member,
    Payment,
    ShareWeights,
    Transfer,
)


@dataclass(frozen=True)
class Recording:
    """Who recorded an accepted payment and when they recorded it."""

    member: Member
    at: Instant
    """The instant the member recorded the payment, normalized to UTC."""


@dataclass(frozen=True)
class PaymentFacts:
    """A recorded transfer as it appears in one snapshot.

    The recorder can differ from both parties. Correcting an expense can change
    their balances while the transfer keeps its recorded amount.
    """

    sender: Member
    recipient: Member
    amount: Money
    day: CalendarDate
    """The calendar day the money changed hands."""

    recording: Recording


@dataclass(frozen=True)
class ExpenseFacts:
    """One expense's current charge, contributions, and allocated shares.

    The split determines the shares. Both the payer contributions and the
    allocated shares add up to the charge.
    """

    charge: Money
    day: CalendarDate
    paid_by: AmountsByMember
    """The amount each payer paid the merchant."""

    split: DatedDefinition | ShareWeights
    """The named definition in effect on the expense date, or the expense's one-off weights."""

    shares: AmountsByMember
    """The amount each participant is responsible for."""

    @property
    def definition(self) -> DatedDefinition | None:
        """The named split and effective definition, or None for a one-off expense."""
        return self.split if isinstance(self.split, DatedDefinition) else None


type Suggestions = tuple[Transfer, ...]
"""The Circle's suggested payments in display order. An empty tuple means no payments are due."""

type History = tuple[RecordedAction, ...]
"""All edits accepted by the Circle, in acceptance order."""


@dataclass(frozen=True)
class Snapshot:
    """The state of one group at one point in a run. Later steps preserve this snapshot.

    Expense and payment IDs are local to this group. Settlement suggestions
    use the balances at this point in the run.
    """

    name: str
    balances: AmountsByMember
    """Every member's balance. Positive means they can collect, negative means they owe,
    and zero means they are settled in this group.
    """

    definitions: tuple[DefineTerms, ...]
    expenses: frozendict[str, ExpenseFacts]
    suggestions: Suggestions
    history: History

    def suggestions_for(self, member: Member) -> Suggestions:
        """Return the member's incoming and outgoing suggestions in recorded order."""
        return tuple(t for t in self.suggestions if member in (t.sender, t.recipient))

    @cached_property
    def payments(self) -> frozendict[str, PaymentFacts]:
        """Look up accepted payments by ID, in the order the Circle recorded them.

        Each transfer and its recording details come from the same history entry.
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
    """An expected history entry that the financial rules could never accept."""

    edit: RecordedAction
    reason: str


type ExpectedHistory = tuple[RecordedAction | UnrecordableEdit, ...]
"""The edits a story expects, preserving the reason for any invalid entry."""

type Fact = (
    Money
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
"""A value a check can compare. A one-off expense has None for its named split definition."""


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


@dataclass(frozen=True)
class AttemptResult:
    """An attempted action and the Circle's response.

    Only an ordinary action that the Circle accepts advances the ledger.
    An expected rejection preserves the previous snapshot even if the
    action would succeed. In that case the observation is Accepted and
    the attempt fails its expectation.
    """

    location: Location
    step: RecordedAction | s.Rejects
    observation: Accepted | Rejected
    before: Snapshot
    after: Snapshot
    focus_member: Member | None = None
    """The member whose perspective opens this story, set on at most one attempt."""

    commentary: str | None = None
    """The author's explanation of this attempt. It has no effect on the verdict."""

    @property
    def committed(self) -> bool:
        """Whether the attempt advanced the ledger.

        Rejections and rejection trials reuse the prior snapshot, even when
        the Circle accepted the proposed edit during a trial.
        """
        return self.after is not self.before

    @property
    def edit(self) -> RecordedAction:
        """Return the normalized edit on acceptance or the original proposal on rejection.

        An accepted trial also has a normalized edit. Check committed to see
        whether the edit entered the ledger.
        """
        if isinstance(self.observation, Accepted):
            return self.observation.edit
        return self.step.attempt if isinstance(self.step, s.Rejects) else self.step

    @property
    def passed(self) -> bool:
        """An ordinary action must succeed. An expected rejection must match the exact reason."""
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
    """A check against one snapshot. Reading the result reuses the recorded values
    and leaves the Circle unchanged.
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
        """The value the story expects, with any history entries normalized."""
        return self.checked[1]

    @property
    def actual(self) -> Fact | Missing:
        """The observed value. A one-off expense has no named definition (None).
        An unknown expense, member, or payment yields Missing.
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
    """Everything observed during one execution, in the order it happened.

    initial contains the founding groups before any fixture actions ran. steps
    includes fixture setup and scenario steps through the first failed verdict. final
    contains each group's last committed state, including any setup completed before
    a failure.

    Use each step's location to distinguish fixture history from story steps.
    A renderer can read the title, the optional scenario description, and the
    step outcomes directly from the result.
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
        states = dict(self.initial)
        for attempt in self.attempts:
            states[attempt.location.group_key] = attempt.after
            if attempt is stop:
                break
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
        """True when every executed step passed, including fixture steps. An empty run
        passes. Execution stops at the first failed verdict, so any failure is the
        final recorded step.
        """
        return not self.steps or self.steps[-1].passed
