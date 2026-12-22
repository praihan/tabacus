"""Tabacus calculates how members share expenses and settle their balances within a Circle.

An expense records a final cost, signed contributions, and how members agreed to
share it. A payment records how much counts as paid by one member to another,
including any amount forgiven. A named split defines weights that can apply
to several expenses from a given date.

Start with Circle.create(name, members). Submit each change through
circle.with_change(change, by=member, recorded_at=instant). It returns the next
snapshot. The caller supplies the calendar dates and recording instants, so
the same sequence of inputs gives the same history.

Use explore(circle) to read each expense's shares, each member's balance, and
the suggested payments for that snapshot. Each Circle settles independently.

Import the public types and functions from tabacus_rules. The groups, splits,
expenses, payments, and balances modules explain the corresponding rules.
"""

from ._amounts import NonNegativeCents, PositiveCents, SignedCents
from ._errors import RuleViolation
from .balances import GroupView, SuggestedPayment, explore
from .dates import CalendarDate, Instant
from .expenses import (
    AddExpense,
    DeleteExpense,
    EditExpense,
    ExpenseContributions,
    ExpenseSplit,
    ExpenseView,
)
from .groups import Change, Circle, Edit
from .ids import DefinitionId, ExpenseId, MemberId, PaymentId, SplitId
from .payments import DeletePayment, EditPayment, PaymentKind, RecordPayment
from .splits import (
    DefineSplit,
    DeleteSplitDefinition,
    EditSplitDefinition,
    ExactShares,
    ShareWeight,
    SplitWeights,
)

__all__ = [
    "AddExpense",
    "CalendarDate",
    "Change",
    "Circle",
    "DefineSplit",
    "DefinitionId",
    "DeleteExpense",
    "DeletePayment",
    "DeleteSplitDefinition",
    "Edit",
    "EditExpense",
    "EditPayment",
    "EditSplitDefinition",
    "ExactShares",
    "ExpenseContributions",
    "ExpenseId",
    "ExpenseSplit",
    "ExpenseView",
    "GroupView",
    "Instant",
    "MemberId",
    "NonNegativeCents",
    "PaymentId",
    "PaymentKind",
    "PositiveCents",
    "RecordPayment",
    "RuleViolation",
    "ShareWeight",
    "SignedCents",
    "SplitId",
    "SplitWeights",
    "SuggestedPayment",
    "explore",
]
