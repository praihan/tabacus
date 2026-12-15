"""Build ordinary ledgers for bounded searches with the public rules API.

A balance vector lists members in ID order, starting at 1. Negative amounts
are debts. A unit normally represents $10. The dated save search works in
cents instead. The synthetic receipt is only a way to present balances to
the planner, so use Casebook to check the real sequence of edits and payments.
"""

from collections.abc import Iterator, Sequence
from datetime import UTC, date, datetime
from functools import lru_cache
from itertools import combinations, pairwise, product
from math import gcd
from random import Random

from tabacus_rules import (
    AddExpense,
    CalendarDate,
    Circle,
    ExpenseId,
    Instant,
    MemberId,
    NonNegativeCents,
    ShareWeight,
    SplitWeights,
    explore,
)

type Balances = tuple[int, ...]
type Leg = tuple[int, int, int]
"""Sender ID, recipient ID and positive amount in the balance vector's units."""

SEED = 20261213

day = CalendarDate(date(2026, 12, 12))
stamp = Instant(datetime(2026, 12, 12, 18, tzinfo=UTC))


def _balanced(prefix: Sequence[int], limit: int) -> tuple[int, ...] | None:
    last = -sum(prefix)
    if last == 0 or abs(last) > limit:
        return None
    balances = (*prefix, last)
    if 2 <= sum(x < 0 for x in balances) <= len(balances) - 2:
        return balances
    return None


def states(size: int, limit: int, count: int | None) -> Iterator[Balances]:
    """Enumerate labeled groups with two members on each side, or sample with a fixed seed."""
    if size < 4 or limit < 1 or (size % 2 and limit == 1) or (count is not None and count < 1):
        raise ValueError("Choose bounds that permit a balanced group and a positive sample size.")
    values = (*range(-limit, 0), *range(1, limit + 1))
    if count is None:
        for prefix in product(values, repeat=size - 1):
            if (balances := _balanced(prefix, limit)) is not None:
                yield balances
        return

    rng = Random(SEED)
    for _ in range(count):
        while True:
            prefix = rng.choices(values, k=size - 1)
            if (balances := _balanced(prefix, limit)) is not None:
                yield balances
                break


def receipt(balances: Balances, *, unit_cents: int = 1000) -> Circle:
    """Realize an exact balance vector using one bill. Settled members stay in the Circle."""
    if sum(balances) or not any(balances) or unit_cents <= 0:
        raise ValueError("A receipt needs nonzero balances summing to zero and a positive unit.")
    contributions = {}
    weights = {}
    names = {}
    for index, amount in enumerate(balances, 1):
        person = MemberId(index)
        names[person] = f"Member {index}"
        if amount > 0:
            contributions[person] = NonNegativeCents(unit_cents * amount)
        elif amount < 0:
            weights[person] = ShareWeight(-amount)
    charge = NonNegativeCents(sum(contributions.values()))
    bill = AddExpense(ExpenseId("tickets"), day, charge, contributions, SplitWeights(weights))
    return Circle.create("Tickets", names).with_change(bill, by=MemberId(1), recorded_at=stamp)


def after(balances: Balances, leg: Leg) -> Balances:
    """Apply a payment to signed balances, preserving the order of the members."""
    updated = list(balances)
    a, b, x = leg
    updated[a - 1] += x
    updated[b - 1] -= x
    return tuple(updated)


@lru_cache(maxsize=60_000)
def suggested(balances: Balances, *, unit_cents: int = 1000) -> tuple[Leg, ...]:
    """Ask the simulator for the plan and check that no transfer loses precision."""
    if not any(balances):
        return ()
    plan = explore(receipt(balances, unit_cents=unit_cents)).suggested_payments
    assert all(t.amount_cents % unit_cents == 0 for t in plan)
    return tuple((t.sender, t.recipient, t.amount_cents // unit_cents) for t in plan)


def allocations(total: int, count: int) -> Iterator[tuple[int, ...]]:
    """Yield all ordered ways to split a total into positive whole units."""
    for cuts in combinations(range(1, total), count - 1):
        yield tuple(b - a for a, b in pairwise((0, *cuts, total)))


def rosters(members: int, cap: int) -> list[tuple[int, ...]]:
    """Zero means absent. Keep one representative of each proportional split."""
    return [w for w in product(range(cap + 1), repeat=members) if gcd(*w) == 1]


@lru_cache(maxsize=4096)
def shares(weights: tuple[int, ...], price: int) -> tuple[int, ...]:
    """Read the rule engine's cent allocation, including zeroes for absent members."""
    ids = tuple(MemberId(i + 1) for i in range(len(weights)))
    roster = SplitWeights(
        {person: ShareWeight(w) for person, w in zip(ids, weights, strict=True) if w}
    )
    participants = Circle.create("Class", {person: str(person) for person in ids})
    bill = AddExpense(ExpenseId("class"), day, NonNegativeCents(price), ids[0], roster)
    view = explore(participants.with_change(bill, by=ids[0], recorded_at=stamp))
    parts = view.expenses[bill.expense_id].shares_cents
    return tuple(parts.get(person, 0) for person in ids)
