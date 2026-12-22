"""Summarize member activity and compare recorded snapshots across an event.

Balances, expense shares and suggested payments can change independently.
The viewer reads these facts from Casebook and totals the recorded activity
for display. Settlement calculations stay in tabacus_rules.

Keep suggestions in recorded order for display. To highlight changes,
compare the suggested payments themselves.

    Before                       After
    Ana to Dev $10               Bo to Cy $20
    Bo to Cy $20                 Ana to Dev $10

Reordering alone leaves everyone's suggested payments unchanged.
A new recipient changes the sender's plan even if the amount stays
the same.

Research verification compares separate executions of the same story.
There, even a difference in ordering matters for reproducibility.
"""

from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from typing import assert_never

from casebook import Member, Money, PaymentKind, SuggestedPayment
from casebook.results import Snapshot, Suggestions

from ._timeline import Stop


@dataclass(frozen=True)
class MemberAccount:
    """One member's recorded balance, suggestions and activity totals in cents."""

    member: Member
    """The member whose account is being presented."""

    balance: Money
    """Recorded balance. Positive means the member can collect, negative means they owe."""

    contributions: int
    """Signed contributions across all expenses."""

    share: int
    """Total allocated share of expenses."""

    sent: int
    """Ordinary payments made to other members."""

    received: int
    """Ordinary payments received from other members."""

    debt_forgiven: int
    """How much other members forgave this member."""

    credit_forgiven: int
    """How much this member forgave others."""

    suggestions: Suggestions
    """Incoming and outgoing suggested payments in recorded order."""


def suggested_senders(before: Suggestions, after: Suggestions) -> tuple[Member, ...]:
    """List each sender once, keeping the original order and appending new senders.

    Keep senders who no longer have a suggested payment.
    """
    return tuple(dict.fromkeys(t.sender for t in (*before, *after)))


def changed_suggestions(before: Suggestions, after: Suggestions) -> set[SuggestedPayment]:
    """Return each suggestion whose occurrence count changed, including removals.

    A new sender, recipient or amount replaces the old suggestion. Reordering
    alone leaves the set empty.
    """
    old, new = Counter(before), Counter(after)
    return set(old - new) | set(new - old)


def share_changes(stop: Stop) -> Iterator[tuple[str, Money | None, Money | None, list[Member]]]:
    """Group members with the same change of share on a bill.

    Yield (expense ID, previous share, current share, members) in expense
    order, preserving Circle order within each group. None means absent.
    Adding or removing a zero-cent share still counts as a change.
    """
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
    """Total contributions, shares and payments in the selected snapshot.

    A correction can change expense totals while recorded payments
    retain their original amounts.
    """
    bills = state.expenses.values()
    sent = received = debt_forgiven = credit_forgiven = 0
    for payment in state.payments.values():
        amount = payment.amount.cents
        match payment.kind:
            case PaymentKind.ORDINARY:
                if payment.sender == member:
                    sent += amount
                elif payment.recipient == member:
                    received += amount
            case PaymentKind.FORGIVENESS:
                if payment.sender == member:
                    debt_forgiven += amount
                elif payment.recipient == member:
                    credit_forgiven += amount
            case _:
                assert_never(payment.kind)
    return MemberAccount(
        member=member,
        balance=state.balances[member],
        contributions=sum(
            b.contributions[member].cents for b in bills if member in b.contributions
        ),
        share=sum(b.shares[member].cents for b in bills if member in b.shares),
        sent=sent,
        received=received,
        debt_forgiven=debt_forgiven,
        credit_forgiven=credit_forgiven,
        suggestions=state.suggestions_for(member),
    )
