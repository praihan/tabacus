"""Prepare member accounts and compare recorded facts without formatting them."""

from collections import Counter
from dataclasses import dataclass
from typing import Literal

from casebook import Member, Money
from casebook.results import Snapshot, Suggestions

from ._timeline import Stop

type PlanChange = Literal["routes", "amounts"] | None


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


@dataclass(frozen=True)
class MemberChange:
    """One person's accounts, changed bill shares and plan differences at an event."""

    stop: Stop
    before: MemberAccount
    after: MemberAccount
    changed_bills: tuple[str, ...] = ()
    new_share: Money | None = None
    plan_change: PlanChange = None

    @property
    def member(self) -> Member:
        """The subject of both accounts, independent of the reader's perspective."""
        return self.after.member

    @property
    def balance_changed(self) -> bool:
        """Whether the recorded balance moved, including a change of sign."""
        return self.before.balance != self.after.balance

    @property
    def routes_changed(self) -> bool:
        """Whether the two active plans differ in who pays whom."""
        return self.plan_change == "routes"


def _member_plan(state: Snapshot, member: Member) -> Suggestions:
    return tuple(t for t in state.suggestions if member in (t.sender, t.recipient))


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
        suggestions=_member_plan(state, member),
    )


def plan_change(old: Suggestions, new: Suggestions) -> PlanChange:
    """Compare two active member plans. Reordering, starting or settling is not a switch."""
    if not old or not new or Counter(old) == Counter(new):
        return None
    if Counter((t.sender, t.recipient) for t in old) == Counter(
        (t.sender, t.recipient) for t in new
    ):
        return "amounts"
    return "routes"


def member_change(stop: Stop, member: Member) -> MemberChange:
    """Keep a new expense's share separate from changed shares on existing bills.

    One attempt adds at most one bill. A correction can affect several, kept in ledger
    order. A missing share differs from a recorded zero even when all account totals agree.
    """
    old, new = stop.before, stop.state
    before = member_account(old, member)
    if old is new:
        return MemberChange(stop, before, before)

    after = member_account(new, member)
    changed_bills = []
    new_share = None
    for key, bill in new.expenses.items():
        share = bill.shares.get(member)
        previous = old.expenses.get(key)
        if previous is None:
            new_share = share
        elif previous.shares.get(member) != share:
            changed_bills.append(key)
    return MemberChange(
        stop,
        before,
        after,
        changed_bills=tuple(changed_bills),
        new_share=new_share,
        plan_change=plan_change(before.suggestions, after.suggestions),
    )


def affected_member(before: Snapshot, after: Snapshot) -> Member | None:
    """Prefer a switched debtor, especially one whose balance did not move."""

    def priority(member: Member) -> int:
        old, new = before.balances[member].cents, after.balances[member].cents
        switched = (
            plan_change(_member_plan(before, member), _member_plan(after, member)) == "routes"
        )
        if old < 0 or new < 0:
            if switched:
                return 0 if old == new else 1
            if old != new:
                return 2
        if old != new:
            return 3
        return 4 if switched else 5

    return min(after.balances, key=priority, default=None)
