"""Values yielded by stories. A check describes an observation at its position."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass

from .amounts import Money
from .vocabulary import ExpenseRef, Member, Payment, RecordedAction, Transfer


@dataclass(frozen=True)
class BalanceEquals:
    member: Member
    amount: Money


@dataclass(frozen=True)
class BalancesEqual:
    amounts: frozendict[Member, Money]


@dataclass(frozen=True)
class EveryoneSettled:
    pass


@dataclass(frozen=True)
class SuggestionsEqual:
    transfers: tuple[Transfer, ...]


@dataclass(frozen=True)
class HistoryEquals:
    actions: tuple[RecordedAction, ...]


@dataclass(frozen=True)
class EditCountEquals:
    count: int


@dataclass(frozen=True)
class SharesEqual:
    expense: ExpenseRef
    amounts: frozendict[Member, Money]


@dataclass(frozen=True)
class UsesDefinition:
    expense: ExpenseRef
    definition_id: str


@dataclass(frozen=True)
class PaymentAmount:
    payment: Payment
    amount: Money


@dataclass(frozen=True)
class PaymentDate:
    payment: Payment
    day: str


@dataclass(frozen=True)
class PaymentRecorder:
    payment: Payment
    member: Member
    at: str | None


@dataclass(frozen=True)
class Rejects:
    attempt: RecordedAction
    because: str


type Check = (
    BalanceEquals
    | BalancesEqual
    | EveryoneSettled
    | SuggestionsEqual
    | HistoryEquals
    | EditCountEquals
    | SharesEqual
    | UsesDefinition
    | PaymentAmount
    | PaymentDate
    | PaymentRecorder
)
type CircleStep = RecordedAction | Check | Rejects


@dataclass(frozen=True)
class ScopedStep:
    key: str
    step: CircleStep


def in_group(key: str) -> Callable[[CircleStep], ScopedStep]:
    def scope(step: CircleStep) -> ScopedStep:
        return ScopedStep(key, step)

    return scope


type Step = CircleStep | ScopedStep
type Steps = Iterator[Step]
