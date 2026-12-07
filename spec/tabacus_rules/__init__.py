"""Tabacus models how people share bills and settle up within a group.

A bill records what someone paid. A split describes how members agreed
to share the cost. A payment records money one member sent another.
Together, these records explain what each member owes or can collect.

Bills, payments, and split definitions use `CalendarDate`, for example
`CalendarDate(date(2026, 9, 1))`. A timestamp, even at midnight, cannot
specify the intended calendar day by itself.

Create a Circle with `Circle.create(name, members)`. It starts with its
founding members and no entries. Use `circle.with_change(change, by=member,
recorded_at=instant)` to get the next snapshot. The caller supplies the
acceptance time, for example `Instant(datetime(2026, 10, 1, 17, 0, tzinfo=UTC))`.
An instant requires a timezone and is stored in UTC. History follows
acceptance order even when two changes have the same recording time.

The `tabacus_rules` package exports its public types and functions directly.

- `groups` defines `Circle`, the group type currently implemented.
  `Change`, `Circle.with_change`, and `Edit` describe what members can record and
  how the Circle keeps its history.
- `splits` defines `DefineSplit` and `EditSplitDefinition`. Both use
  `SplitWeights` to hold one `ShareWeight` per participant. The bill
  date determines which terms apply.
- `expenses` defines `AddExpense`, `EditExpenseCharge`, and `ExpenseView`.
  The bill keeps its payer contributions and its one-off or named split.
  The charge and each payer's merchant payment use `NonNegativeCents`.
- `payments` defines `RecordPayment` for transfers between members.
  Recorded payments and suggested transfers both use `PositiveCents`
  from `_amounts` for their amounts.
- `balances` defines `explore`, `GroupView`, and `Transfer`. It
  calculates balances and suggests payments that would settle them.
- `_ids` defines the IDs for members, splits, definitions, expenses,
  and payments. `_errors` defines `RuleViolation` for rejected records
  and changes.
"""

from ._amounts import NonNegativeCents, PositiveCents
from ._dates import CalendarDate, Instant
from ._errors import RuleViolation
from ._ids import DefinitionId, ExpenseId, MemberId, PaymentId, SplitId
from .balances import GroupView, Transfer, explore
from .expenses import AddExpense, EditExpenseCharge, ExpensePayers, ExpenseView
from .groups import Change, Circle, Edit
from .payments import RecordPayment
from .splits import DefineSplit, EditSplitDefinition, ShareWeight, SplitWeights

__all__ = [
    "AddExpense",
    "CalendarDate",
    "Change",
    "Circle",
    "DefineSplit",
    "DefinitionId",
    "Edit",
    "EditExpenseCharge",
    "EditSplitDefinition",
    "ExpenseId",
    "ExpensePayers",
    "ExpenseView",
    "GroupView",
    "Instant",
    "MemberId",
    "NonNegativeCents",
    "PaymentId",
    "PositiveCents",
    "RecordPayment",
    "RuleViolation",
    "ShareWeight",
    "SplitId",
    "SplitWeights",
    "Transfer",
    "explore",
]
