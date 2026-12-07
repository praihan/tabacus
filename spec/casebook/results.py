"""Read-only facts shared by execution and reporting. Amounts are in the group's currency."""

from dataclasses import dataclass
from typing import Literal

from .declaration.amounts import Money
from .declaration.steps import CircleStep
from .declaration.vocabulary import (
    AmountsByMember,
    DefineTerms,
    Member,
    RecordedAction,
    SplitAgreement,
    Transfer,
)


@dataclass(frozen=True)
class Recording:
    """The group member who entered an accepted payment and the instant they recorded
    it. at is expressed in UTC.
    """

    member: Member
    at: str


@dataclass(frozen=True)
class PaymentFacts:
    """A recorded transfer as it appears in one snapshot.

    sender, recipient, amount, and day describe the transfer. recording identifies
    who entered it and when. Correcting an expense can change the group's balances while
    this transfer keeps its recorded amount.
    """

    sender: Member
    recipient: Member
    amount: Money
    day: str
    recording: Recording


@dataclass(frozen=True)
class ExpenseFacts:
    """One expense's current charge, contributions, and allocated shares.

    paid_by gives the exact amount each payer covered. shares gives the amount each
    participant is responsible for. split preserves the agreement used to calculate
    those shares. definition_id identifies the effective definition of a named split
    and is None for a one-off.
    """

    charge: Money
    day: str
    paid_by: AmountsByMember
    split: SplitAgreement
    definition_id: str | None
    shares: AmountsByMember


@dataclass(frozen=True)
class Snapshot:
    """The state of one group at one point in a run. Later steps preserve this snapshot.

    balances includes every member. Positive means money to collect, negative means
    money owed, and zero means settled. Expense and payment IDs are local to this group.
    history lists its accepted edits in order. suggestions describes the settlement
    plan at this point in time.
    """

    name: str
    balances: AmountsByMember
    definitions: tuple[DefineTerms, ...]
    expenses: frozendict[str, ExpenseFacts]
    payments: frozendict[str, PaymentFacts]
    suggestions: tuple[Transfer, ...]
    history: tuple[RecordedAction, ...]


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


type Fact = (
    Money
    | Member
    | Recording
    | int
    | str
    | None
    | AmountsByMember
    | tuple[Transfer, ...]
    | tuple[RecordedAction, ...]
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
    """Where an executed step came from.

    story_id identifies the fixture or scenario that supplied the step. number starts
    at one for each execution of that fixture or scenario. phase tells which kind of
    declaration was running. group_key holds the local group key, or None for a
    single unkeyed start.
    """

    story_id: str
    phase: Literal["fixture", "scenario"]
    number: int
    group_key: str | None


@dataclass(frozen=True)
class StepResult:
    """The outcome of one step in its selected group.

    observation records what happened: an action was accepted or rejected, or a check
    compared an expected value with an actual value. passed tells whether that
    observation matched the story's expectation.

    before and after describe the group's state on either side of the step. Only an
    accepted action step advances the group. Every expectation leaves the group in
    the same state, including expect(group).rejects(...).

    A failed step is the last step in the run. For example, if rejects(...) tries a
    valid action, observation is Accepted, passed is False, and after equals before.
    """

    location: Location
    step: CircleStep
    observation: Accepted | Rejected | Comparison
    passed: bool
    before: Snapshot
    after: Snapshot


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
    def passed(self) -> bool:
        """True when every executed step passed, including fixture steps. An empty run
        passes. Execution stops at the first failed verdict, so any failure is the
        final recorded step.
        """
        return not self.steps or self.steps[-1].passed
