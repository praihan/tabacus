"""A Circle's balances show what each member owes or can collect.

- `explore` calculates bill shares and balances from one Circle snapshot.
- `GroupView` holds those results and the suggested transfers that would
  settle the Circle.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache

from ._amounts import PositiveCents
from ._errors import RuleViolation
from ._ids import ExpenseId, MemberId
from .expenses import ExpenseView, _allocate
from .groups import Circle
from .splits import _definition_for


@dataclass(frozen=True, order=True)
class Transfer:
    """A transfer is one suggested payment in the Circle's settlement plan.

    - The sender and recipient are different members of the Circle.
      The sender owes money. The recipient has money to collect and may
      differ from the person who paid the original bill.
    - The suggested amount is a `PositiveCents` value.
    - Members can make the suggested payments in any order. Each sender
      can pay directly without first collecting from another member.
    - A suggestion affects balances only when someone records the payment.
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
        best: tuple[Transfer, ...] | None = None
        for sender, debt in remaining.items():
            if debt >= 0:
                continue
            for recipient, credit in remaining.items():
                if credit <= 0:
                    continue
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
    """A group view shows the financial position of one Circle at one snapshot.

    - `expenses` gives each bill's split definition and each participant's
      share of that bill.
    - `balances_cents` includes every member. A positive balance means the
      member can collect money. A negative balance means they owe money.
      A member at zero is settled, even if others still owe money.
    - `suggested_payments` lists the transfers that would bring every
      balance to zero. It is empty when everyone is settled.
    """

    expenses: Mapping[ExpenseId, ExpenseView]
    balances_cents: Mapping[MemberId, int]
    suggested_payments: tuple[Transfer, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "expenses", frozendict(self.expenses))
        object.__setattr__(self, "balances_cents", frozendict(self.balances_cents))


def explore(group: Circle) -> GroupView:
    """Calculate bill shares, member balances, and a settlement plan for one Circle.

    - Each bill uses the split definition in effect on its bill date.
      Each participant's share is a whole number of cents.
    - A member's balance equals what they paid merchants, minus their
      shares of bills, plus payments they sent, minus payments they received.
    - Across the Circle, member balances add up to zero.
    - The same snapshot produces the same shares, balances, and suggestions
      every time.

    Ari pays $18 for a meal shared equally with Lin. After Lin pays Ari $4
    and they record it, Lin owes $5 and Ari has $5 to collect. The meal
    breakdown still shows $9 each.
    """
    balances = dict.fromkeys(group.members, 0)
    expenses: dict[ExpenseId, ExpenseView] = {}
    for bill in group.expenses:
        definition = _definition_for(
            group.definitions, bill.split_id, bill.date, expense_id=bill.expense_id
        )
        shares = _allocate(bill.charge_cents, definition.shares)
        expenses[bill.expense_id] = ExpenseView(definition.definition_id, shares)
        balances[bill.paid_by] += bill.charge_cents
        for member, share in shares.items():
            balances[member] -= share
    for payment in group.payments:
        balances[payment.sender] += payment.amount_cents
        balances[payment.recipient] -= payment.amount_cents
    return GroupView(expenses, balances, _settle(balances))
