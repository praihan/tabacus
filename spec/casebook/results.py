"""Read-only facts shared by execution and reporting. Amounts are in the group's currency."""

from dataclasses import dataclass
from typing import Literal

from tabacus_rules.dates import CalendarDate, Instant

from .declaration.amounts import Money
from .declaration.expectations import Check, Rejects
from .declaration.vocabulary import (
    AmountsByMember,
    DatedDefinition,
    DefineTerms,
    Member,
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
    payments: frozendict[str, PaymentFacts]
    suggestions: tuple[Transfer, ...]
    history: tuple[RecordedAction, ...]
    """All edits accepted by this group, in acceptance order."""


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


type Fact = (
    Money
    | Member
    | Recording
    | DatedDefinition
    | CalendarDate
    | int
    | str
    | None
    | AmountsByMember
    | tuple[Transfer, ...]
    | tuple[RecordedAction | UnrecordableEdit, ...]
)
"""A value a check can compare, such as an amount, date, recorder, or sequence of edits. None
is a valid value for an absent optional field.
"""


@dataclass(frozen=True)
class Comparison:
    """The expected value and the value read from the snapshot. If the referenced
    subject could not be found, actual is Missing.
    """

    expected: Fact
    actual: Fact | Missing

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
    final: Groups
    description: str | None = None

    @property
    def attempts(self) -> tuple[AttemptResult, ...]:
        """Return the original attempts in execution order, including setup and rejections."""
        return tuple(step for step in self.steps if isinstance(step, AttemptResult))

    @property
    def focus(self) -> AttemptResult | None:
        """Return the marked attempt if the story reached it."""
        return next((step for step in self.attempts if step.focus_member is not None), None)

    def at_focus(self) -> Groups:
        """Return every Circle just after the marked attempt, excluding later edits.

        Raise ValueError if the story has no focus or stopped before reaching it.
        """
        states = dict(self.initial)
        for step in self.attempts:
            states[step.location.group_key] = step.after
            if step.focus_member is not None:
                return frozendict(states)
        raise ValueError(f"{self.story_id} did not reach a focus.")

    @property
    def passed(self) -> bool:
        """True when every executed step passed, including fixture steps. An empty run
        passes. Execution stops at the first failed verdict, so any failure is the
        final recorded step.
        """
        return not self.steps or self.steps[-1].passed
