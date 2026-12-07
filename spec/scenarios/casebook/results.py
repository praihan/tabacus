"""Read-only facts shared by execution and reporting. Amounts are in the group's currency."""

from dataclasses import dataclass
from typing import Literal

from .declaration.amounts import Money
from .declaration.steps import CircleStep
from .declaration.vocabulary import DefineTerms, Member, NamedSplit, RecordedAction, Transfer


@dataclass(frozen=True)
class Recording:
    member: Member
    at: str


@dataclass(frozen=True)
class PaymentFacts:
    sender: Member
    recipient: Member
    amount: Money
    day: str
    recording: Recording


@dataclass(frozen=True)
class ExpenseFacts:
    charge: Money
    day: str
    paid_by: frozendict[Member, Money]
    split: NamedSplit | frozendict[Member, int]
    definition_id: str | None
    shares: frozendict[Member, Money]


@dataclass(frozen=True)
class Snapshot:
    name: str
    balances: frozendict[Member, Money]
    definitions: tuple[DefineTerms, ...]
    expenses: frozendict[str, ExpenseFacts]
    payments: frozendict[str, PaymentFacts]
    suggestions: tuple[Transfer, ...]
    history: tuple[RecordedAction, ...]


@dataclass(frozen=True)
class Accepted:
    edit: RecordedAction


@dataclass(frozen=True)
class Rejected:
    reason: str


@dataclass(frozen=True)
class Missing:
    subject: str


type Fact = (
    Money
    | Member
    | Recording
    | int
    | str
    | None
    | frozendict[Member, Money]
    | tuple[Transfer, ...]
    | tuple[RecordedAction, ...]
)


@dataclass(frozen=True)
class Comparison:
    """The values actually compared, including missing entries."""

    expected: Fact
    actual: Fact | Missing

    @property
    def matches(self) -> bool:
        return self.expected == self.actual


@dataclass(frozen=True)
class Location:
    story_id: str
    phase: Literal["fixture", "scenario"]
    number: int
    group_key: str | None


@dataclass(frozen=True)
class StepResult:
    location: Location
    step: CircleStep
    observation: Accepted | Rejected | Comparison
    passed: bool
    before: Snapshot
    after: Snapshot


type Groups = frozendict[str | None, Snapshot]


@dataclass(frozen=True)
class RunResult:
    story_id: str
    title: str
    initial: Groups
    steps: tuple[StepResult, ...]
    final: Groups

    @property
    def passed(self) -> bool:
        return not self.steps or self.steps[-1].passed
