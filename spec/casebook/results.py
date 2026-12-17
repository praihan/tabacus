"""Read-only facts shared by execution and reporting. Amounts are in the group's currency."""

from dataclasses import dataclass
from functools import cached_property
from typing import TYPE_CHECKING, Literal, overload

from tabacus_rules.dates import CalendarDate, Instant

from .declaration.amounts import Money
from .declaration.expectations import Check, Rejects
from .declaration.vocabulary import (
    AmountsByMember,
    DatedDefinition,
    DefineTerms,
    Member,
    Pay,
    RecordedAction,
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
class Comparison:
    """Compare a story's expectation with the same kind of fact from the snapshot.

    A missing subject produces Missing. A one-off expense exists but has no
    named definition, so its observed definition is None. Suggestions and
    history are always available, even when empty. Only expected history can
    contain an edit the Circle could never record.

    >>> from casebook import cents
    >>> Comparison(cents(0), cents(0)).matches
    True
    >>> Comparison(cents(0), Missing("rent")).matches
    False
    """

    expected: Fact
    actual: Fact | Missing

    # Constrain pairs for type checkers while keeping the generated dataclass constructor.
    if TYPE_CHECKING:

        @overload
        def __init__[T: (Money, int, Member, Recording, CalendarDate, AmountsByMember)](
            self, expected: T, actual: T | Missing
        ) -> None: ...

        @overload
        def __init__(
            self, expected: DatedDefinition, actual: DatedDefinition | None | Missing
        ) -> None: ...

        @overload
        def __init__(self, expected: Suggestions, actual: Suggestions) -> None: ...

        @overload
        def __init__(self, expected: ExpectedHistory, actual: History) -> None: ...

    @property
    def matches(self) -> bool:
        """True when the expected and actual values compare equal. A missing subject
        fails the comparison.
        """
        return self.expected == self.actual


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
    step: RecordedAction | Rejects
    observation: Accepted | Rejected
    before: Snapshot
    after: Snapshot
    focus_member: Member | None = None
    """The member whose perspective opens this story, set on at most one attempt."""

    commentary: str | None = None
    """The author's explanation of this attempt. It has no effect on the verdict."""

    @property
    def passed(self) -> bool:
        """An ordinary action must succeed. An expected rejection must match the exact reason."""
        if isinstance(self.step, Rejects):
            return (
                isinstance(self.observation, Rejected)
                and self.observation.reason == self.step.because
            )
        return isinstance(self.observation, Accepted)


@dataclass(frozen=True)
class CheckResult:
    """A comparison against the Circle's state at one point in the story."""

    location: Location
    step: Check
    observation: Comparison
    before: Snapshot

    @property
    def passed(self) -> bool:
        """True when the observed value matches the expected value."""
        return self.observation.matches

    @property
    def after(self) -> Snapshot:
        """A check leaves the Circle unchanged and reuses the same snapshot."""
        return self.before


StepResult = AttemptResult | CheckResult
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
