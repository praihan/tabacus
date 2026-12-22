"""Exploration and forgiveness checks use the same balance calculation.

Both start from current ledger records. Only exploration needs a settlement plan.

Related design

- [Balance calculation](../design/balances.md#calculation)
- [Correcting forgiveness](../design/payments.md#corrections)
"""

from collections.abc import Iterable, Sequence

from .expenses import AddExpense, ExpenseView, _expense_view
from .ids import ExpenseId, MemberId
from .payments import RecordPayment
from .splits import DefineSplit


def _tally(
    *,
    members: Iterable[MemberId],
    definitions: Sequence[DefineSplit],
    expenses: Iterable[AddExpense],
    payments: Iterable[RecordPayment],
    excluding: RecordPayment | None = None,
) -> tuple[dict[MemberId, int], dict[ExpenseId, ExpenseView]]:
    """Calculate balances and expense shares, omitting the payment being replaced
    when checking a forgiveness correction.
    """
    balances = dict.fromkeys(members, 0)
    views: dict[ExpenseId, ExpenseView] = {}
    for expense in expenses:
        view = _expense_view(expense, definitions)
        views[expense.expense_id] = view
        for member, amount in expense.contributions_cents.items():
            balances[member] += amount
        for member, share in view.shares_cents.items():
            balances[member] -= share
    for payment in payments:
        if payment is excluding:
            continue
        balances[payment.sender] += payment.amount_cents
        balances[payment.recipient] -= payment.amount_cents
    return balances, views
