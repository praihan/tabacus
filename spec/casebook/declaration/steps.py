"""Values yielded by stories. A check describes an observation at its position."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass

from tabacus_rules.dates import CalendarDate, Instant

from .amounts import Money
from .vocabulary import (
    AmountsByMember,
    DatedDefinition,
    ExpenseRef,
    Member,
    Payment,
    RecordedAction,
    Transfer,
)


@dataclass(frozen=True)
class BalanceEquals:
    """Check one member's signed net balance. A debt is negative, money to collect is
    positive, and a settled balance is zero.
    """

    member: Member
    amount: Money


@dataclass(frozen=True)
class BalancesEqual:
    """Compare the full map of members and signed balances. An omitted member or an
    extra member makes the check fail.
    """

    amounts: AmountsByMember


@dataclass(frozen=True)
class EveryoneSettled:
    """Check that each member of the selected group has a zero balance."""


@dataclass(frozen=True)
class SuggestionsEqual:
    """Compare the entire ordered list of suggested transfers. An empty tuple expects a
    settled plan with no payments to suggest.
    """

    transfers: tuple[Transfer, ...]


@dataclass(frozen=True)
class HistoryEquals:
    """Compare all accepted edits in order, including recorder and instant. The
    expectation's actions are normalized for comparison with the stored history.
    """

    actions: tuple[RecordedAction, ...]


@dataclass(frozen=True)
class EditCountEquals:
    """Check the number of accepted edits in the selected group, counting its fixture
    history.
    """

    count: int


@dataclass(frozen=True)
class SharesEqual:
    """Compare every participant's allocated amount for one expense. The amounts are the
    result of applying the expense's split.
    """

    expense: ExpenseRef
    amounts: AmountsByMember


@dataclass(frozen=True)
class ContributionsEqual:
    """Compare the complete payer allocation for one expense, including zero contributions."""

    expense: ExpenseRef
    amounts: AmountsByMember


@dataclass(frozen=True)
class UsesDefinition:
    """Check the named split and dated definition that supplied the expense's weights."""

    expense: ExpenseRef
    definition: DatedDefinition


@dataclass(frozen=True)
class PaymentAmount:
    """Check the amount that was recorded for the referenced payment."""

    payment: Payment
    amount: Money


@dataclass(frozen=True)
class PaymentDate:
    """Check the calendar date when the referenced payment took place."""

    payment: Payment
    day: CalendarDate


@dataclass(frozen=True)
class PaymentRecorder:
    """Check who recorded the referenced payment. A supplied instant also has to match.
    With at=None, only the recorder is compared.
    """

    payment: Payment
    member: Member
    at: Instant | None


@dataclass(frozen=True)
class Rejects:
    """Try an action as an expectation. The verdict passes only for a rule violation
    with the exact reason in because. The group keeps the state it had before the
    trial.
    """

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
    | ContributionsEqual
    | UsesDefinition
    | PaymentAmount
    | PaymentDate
    | PaymentRecorder
)
"""An expectation that reads a value in the current group and compares it with an expected value."""

type CircleStep = RecordedAction | Check | Rejects
"""A step that executes against one selected Circle: a recorded action, a value check, or an
expected rejection.
"""


@dataclass(frozen=True)
class ScopedStep:
    """A step paired with a local group key. The key selects which group the action
    changes or the expectation checks.
    """

    key: str
    step: CircleStep


def in_group(key: str) -> Callable[[CircleStep], ScopedStep]:
    """Bind a local group key to an action or expectation.

    Use this in a story whose start is a mapping. Every story step must select a
    declared key, including when the mapping has only one group. Stories with a
    single unkeyed start yield their steps directly.

    >>> from casebook import expect, group, in_group
    >>> home = in_group("home")
    >>> check = expect(group).everyone_is_settled()
    >>> step = home(check)
    >>> (step.key, step.step == check)
    ('home', True)
    """

    def scope(step: CircleStep) -> ScopedStep:
        return ScopedStep(key, step)

    return scope


type Step = CircleStep | ScopedStep
"""One item a story can yield. A step with a group key acts on that group. An unkeyed step acts
on the story's single unkeyed start.
"""

type Steps = Iterator[Step]
"""An iterator over the steps of one scenario execution. The runner requests the next item only
after the preceding step passes.
"""
