"""Balances describe one Circle at one snapshot, in whole cents.

explore derives expense shares, balances, and a settlement plan from the
current records. A suggestion describes a possible payment. Recording that
payment is a separate change to the Circle.

Related design

- [Balance calculation](../design/balances.md#calculation)
- [Settlement plans](../design/settlement.md#plans)
- [Stability](../design/settlement.md#stability)
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import assert_never

from ._amounts import PositiveCents
from ._errors import RuleViolation
from .expenses import ExpenseView, _allocate
from .groups import Circle
from .ids import ExpenseId, MemberId
from .splits import DefineSplit, ExactShares, SplitWeights


@dataclass(frozen=True, order=True)
class SuggestedPayment:
    """One suggested payment from a member who owes money to one who can collect.

    In a settlement plan the sender and recipient are distinct. They can settle
    directly, even when someone else covered the expense. A suggestion affects
    the ledger only when a member records a payment.
    """

    sender: MemberId
    recipient: MemberId
    amount_cents: PositiveCents

    def __post_init__(self) -> None:
        if self.sender == self.recipient:
            raise RuleViolation("A payment needs two distinct members.")


def _settle(balances: Mapping[MemberId, int]) -> tuple[SuggestedPayment, ...]:
    """Build a settlement plan by repeatedly choosing the largest possible payment.

    The balances sum to zero. Positive balances represent money to collect,
    negative balances represent money owed.

    The plan is stable. Making a suggested payment early leaves enough money
    for every earlier suggestion. Since outstanding debts and credits can
    only decrease, no larger payment or higher-priority pairing becomes
    possible.

    Each step settles at least one member and takes linear time, giving
    O(n²) time and O(n) space for n members.
    """
    # Work with positive amounts on both sides. Settled members play no part.
    debts = {member: -balance for member, balance in balances.items() if balance < 0}
    credits = {member: balance for member, balance in balances.items() if balance > 0}
    plan: list[SuggestedPayment] = []

    while debts:
        # The most anyone owes and the most anyone can collect
        # together determine the largest possible payment.
        largest_debt = max(debts.values())
        largest_credit = max(credits.values())
        amount = min(largest_debt, largest_credit)

        # Anyone who can send or receive this amount is eligible.
        # For example, if the payment is $60, recipients owed $70 and
        # $90 both qualify. The lower member ID wins.
        sender = min(member for member, debt in debts.items() if debt >= amount)
        recipient = min(member for member, credit in credits.items() if credit >= amount)

        plan.append(SuggestedPayment(sender, recipient, PositiveCents(amount)))

        # Account for this suggestion when choosing the next payment.
        # At least one of these two balances will reach zero.
        debts[sender] -= amount
        credits[recipient] -= amount

        if debts[sender] == 0:
            del debts[sender]
        if credits[recipient] == 0:
            del credits[recipient]

    # Present suggestions in member order, independently of the order
    # in which they were chosen.
    return tuple(sorted(plan))


@dataclass(frozen=True)
class GroupView:
    """Expense breakdowns, member balances and settlement suggestions
    for one snapshot.

    Suggested payments settle the group's outstanding balances and can
    be made in any order. A settled group has no suggested payments.

    Recording a payment exactly as suggested leaves every other suggestion
    unchanged, provided nothing else changes the balances.
    """

    expenses: Mapping[ExpenseId, ExpenseView]
    balances_cents: Mapping[MemberId, int]
    """Every member's balance. Positive means they can collect, negative means they owe,
    and zero means they are settled in this Circle.
    """

    suggested_payments: tuple[SuggestedPayment, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "expenses", frozendict(self.expenses))
        object.__setattr__(self, "balances_cents", frozendict(self.balances_cents))


def explore(group: Circle) -> GroupView:
    """Calculate expense shares, balances, and suggested payments for one Circle snapshot.

    The calculation includes every expense and payment in the supplied snapshot.
    Each member's balance equals their signed contributions minus their expense
    shares, plus payments sent and minus payments received. The balances sum to
    zero. Repeated calls on the same snapshot give the same result.

    Exact shares enter balances as recorded. Round each proportional share down and give the
    remaining cents to the largest fractional remainders. A lower group-member ID
    wins a tie. Here Jo and Maya share $10.01 equally and Maya pays the merchant.

    >>> from datetime import UTC, date, datetime
    >>> from tabacus_rules import AddExpense, CalendarDate, Circle, ExpenseId, Instant
    >>> from tabacus_rules import MemberId, NonNegativeCents, ShareWeight, SplitWeights, explore
    >>> jo, maya = MemberId(2), MemberId(5)
    >>> home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
    >>> day = CalendarDate(date(2026, 9, 12))
    >>> recorded = Instant(datetime(2026, 9, 12, 18, tzinfo=UTC))
    >>> equal = SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)})
    >>> paint = AddExpense(ExpenseId("paint"), day, NonNegativeCents(1001), maya, split=equal)
    >>> view = explore(home.with_change(paint, by=maya, recorded_at=recorded))
    >>> shares = view.expenses[paint.expense_id].shares_cents
    >>> shares[jo], shares[maya]
    (501, 500)
    >>> view.balances_cents[jo], view.balances_cents[maya]
    (-501, 501)
    >>> (payment,) = view.suggested_payments
    >>> (payment.sender, payment.recipient, payment.amount_cents) == (jo, maya, 501)
    True
    """
    balances = dict.fromkeys(group.members, 0)
    expenses: dict[ExpenseId, ExpenseView] = {}
    for expense in group.expenses:
        split = expense.resolve_split(group.definitions)
        match split:
            case ExactShares():
                shares = split.amounts
            case DefineSplit(weights=weights) | (SplitWeights() as weights):
                shares = _allocate(expense.cost_cents, weights)
            case _:
                assert_never(split)
        expenses[expense.expense_id] = ExpenseView(split, shares)
        for member, amount in expense.contributions_cents.items():
            balances[member] += amount
        for member, share in shares.items():
            balances[member] -= share
    for payment in group.payments:
        balances[payment.sender] += payment.amount_cents
        balances[payment.recipient] -= payment.amount_cents
    return GroupView(expenses, balances, _settle(balances))
