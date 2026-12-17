"""Balances describe one Circle at one snapshot, in whole cents.

explore derives expense shares, balances, and a settlement plan from the
current records. A suggestion describes a possible payment. Recording a
transfer is a separate change to the Circle.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache
from typing import assert_never

from ._amounts import PositiveCents
from ._errors import RuleViolation
from .expenses import ExpenseView, _allocate
from .splits import DefineSplit, SplitWeights
lazy from .groups import Circle
lazy from .ids import ExpenseId, MemberId


@dataclass(frozen=True, order=True)
class Transfer:
    """One suggested payment from a member who owes money to one who can collect.

    In a settlement plan the sender and recipient are distinct. They can settle
    directly, even when someone else covered the expense. A suggestion affects
    the ledger only when a member records the transfer as a payment.
    """

    sender: MemberId
    recipient: MemberId
    amount_cents: PositiveCents

    def __post_init__(self) -> None:
        if self.sender == self.recipient:
            raise RuleViolation("A payment needs two distinct members.")


def _settle(balances: Mapping[MemberId, int]) -> tuple[Transfer, ...]:
    """Find a plan that settles every balance in the fewest direct payments.

    - For each pair the plan chooses, the amount is the smaller of the
      sender's remaining debt and the recipient's remaining credit.
    - Among equally short plans, each plan's transfers are ordered by
      sender ID, then recipient ID, then amount in cents. The first
      difference between the ordered plans decides the tie. The lower
      value wins.

    Ana (ID 1) owes $1 and Bo (ID 2) owes $2. Cy (ID 3) can collect $2
    and Dev (ID 4) can collect $1. Ana paying Dev $1 and Bo paying Cy $2
    settles everyone in two payments. Pairing Ana with Cy would take three.

    If all four amounts are $1, both pairings take two payments. Ana is
    the first sender in both plans. Cy has the lower recipient ID, so Ana
    pays Cy and Bo pays Dev.
    """

    @cache
    def best_plan(remaining: frozendict[MemberId, int]) -> tuple[Transfer, ...]:
        debtors = [(member, balance) for member, balance in remaining.items() if balance < 0]
        creditors = [(member, balance) for member, balance in remaining.items() if balance > 0]

        if len(debtors) == 1 or len(creditors) == 1:
            transfers = (
                Transfer(sender, recipient, PositiveCents(min(-debt, credit)))
                for sender, debt in debtors
                for recipient, credit in creditors
            )
            return tuple(sorted(transfers))

        best: tuple[Transfer, ...] | None = None
        for sender, debt in debtors:
            for recipient, credit in creditors:
                amount = min(-debt, credit)
                after_payment = remaining | {sender: debt + amount, recipient: credit - amount}
                transfer = Transfer(sender, recipient, PositiveCents(amount))
                plan = tuple(sorted((transfer, *best_plan(after_payment))))
                if best is None or (len(plan), plan) < (len(best), best):
                    best = plan
        return best or ()

    return best_plan(frozendict(balances))


@dataclass(frozen=True)
class GroupView:
    """The expense breakdowns, member balances, and settlement suggestions for one snapshot.

    suggested_payments contains a plan with the fewest direct payments. For each
    chosen pair, the amount covers the smaller of the remaining debt and credit.
    Among equally short plans, compare the sorted transfers by sender ID, recipient
    ID, and cents. The first plan in that order wins. The transfers can be made in
    any order. A settled Circle has an empty plan.
    """

    expenses: Mapping[ExpenseId, ExpenseView]
    balances_cents: Mapping[MemberId, int]
    """Every member's balance. Positive means they can collect, negative means they owe,
    and zero means they are settled in this Circle.
    """

    suggested_payments: tuple[Transfer, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "expenses", frozendict(self.expenses))
        object.__setattr__(self, "balances_cents", frozendict(self.balances_cents))


def explore(group: Circle) -> GroupView:
    """Calculate expense shares, balances, and suggested payments for one Circle snapshot.

    The calculation includes every expense and payment in the supplied snapshot.
    Each member's balance equals their merchant contributions minus their expense
    shares, plus payments sent and minus payments received. The balances sum to
    zero. Repeated calls on the same snapshot give the same result.

    Shares are in whole cents. Round each proportional share down and give the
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
            case DefineSplit():
                weights = split.weights
            case SplitWeights():
                weights = split
            case _:
                assert_never(split)
        shares = _allocate(expense.charge_cents, weights)
        expenses[expense.expense_id] = ExpenseView(split, shares)
        for member, amount in expense.contributions.items():
            balances[member] += amount
        for member, share in shares.items():
            balances[member] -= share
    for payment in group.payments:
        balances[payment.sender] += payment.amount_cents
        balances[payment.recipient] -= payment.amount_cents
    return GroupView(expenses, balances, _settle(balances))
