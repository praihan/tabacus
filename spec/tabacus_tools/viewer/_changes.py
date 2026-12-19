"""Prepare member accounts and compare recorded facts without formatting them."""

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass

from casebook import Member, Money, Transfer
from casebook.results import Snapshot, Suggestions

from ._timeline import Stop


@dataclass(frozen=True)
class MemberAccount:
    """One member's recorded balance, activity totals in cents and ordered suggestions."""

    member: Member
    balance: Money
    paid: int
    share: int
    sent: int
    received: int
    suggestions: Suggestions


def suggested_senders(before: Suggestions, after: Suggestions) -> tuple[Member, ...]:
    """List each sender once in the original order, appending new senders in plan order."""
    return tuple(dict.fromkeys(t.sender for t in (*before, *after)))


def changed_transfers(before: Suggestions, after: Suggestions) -> set[Transfer]:
    """Identify suggestions added or removed, ignoring changes in display order."""
    old, new = Counter(before), Counter(after)
    return set(old - new) | set(new - old)


def share_changes(stop: Stop) -> Iterator[tuple[str, Money | None, Money | None, list[Member]]]:
    """Group identical transitions on each bill. Missing shares differ from posted zeros."""
    for key, bill in stop.state.expenses.items():
        previous = stop.before.expenses.get(key)
        if previous and previous.shares == bill.shares:
            continue
        changes: dict[tuple[Money | None, Money | None], list[Member]] = {}
        for member in stop.state.balances:
            old = previous.shares.get(member) if previous else None
            new = bill.shares.get(member)
            if old != new:
                changes.setdefault((old, new), []).append(member)
        for (old, new), members in changes.items():
            yield key, old, new, members


def member_account(state: Snapshot, member: Member) -> MemberAccount:
    """Sum recorded lines for display. Keep the snapshot's balance and suggestion order."""
    bills = state.expenses.values()
    payments = state.payments.values()
    return MemberAccount(
        member=member,
        balance=state.balances[member],
        paid=sum(b.paid_by[member].cents for b in bills if member in b.paid_by),
        share=sum(b.shares[member].cents for b in bills if member in b.shares),
        sent=sum(p.amount.cents for p in payments if p.sender == member),
        received=sum(p.amount.cents for p in payments if p.recipient == member),
        suggestions=state.suggestions_for(member),
    )
