"""Render member accounts for the ledger, replay summary and chapter reader.

A new suggestion can require a new account version even when the
balance stays the same. In examples/settlement.py, Bo pays Cy at event 3.

    Event    Ana's balance    Suggested payment
      2        Owes $10          Pay Dev $10
      3        Owes $10          Pay Cy $10

assets/evidence.js finds each member by data-account and reads the
balance and details for the selected event. Keep their ranges aligned.
Chapter illustrations use fixed snapshots.
"""

from collections.abc import Iterator

import htpy as h

from casebook import Member, SuggestedPayment
from casebook.reporting import Names
from casebook.results import Snapshot

from .._changes import MemberAccount, member_account
from .._formatting import amount_for, balance_label, money, record_label
from .._timeline import Stop
from .common import person, token, versions

type AccountVersion = tuple[MemberAccount, dict[str, int | None]]
"""One account and the visibility attributes for its header, balance and details."""


def _totals(account: MemberAccount, *, include_share: bool) -> dict[str, int]:
    totals = {"Contributions": account.contributions}
    if include_share:
        totals["Share of expenses"] = account.share
    totals["Payments made"] = account.sent
    totals["Payments received"] = account.received
    if account.debt_forgiven:
        totals["Forgiven by others"] = account.debt_forgiven
    if account.credit_forgiven:
        totals["Forgiven for others"] = account.credit_forgiven
    return totals


def account_versions(stops: list[Stop], member: Member) -> Iterator[AccountVersion]:
    """Yield the initial account and each subsequent version with its event range."""
    for first, until, account in versions(stops, lambda s: member_account(s.state, member)):
        if until == first.position + 1 or first is stops[-1]:
            yield account, {"data-at": first.position}
        else:
            yield account, {"data-from": first.position, "data-until": until}


def _suggestion(suggestion: SuggestedPayment, member: Member, name: Names) -> h.Element:
    """Group comparisons read only .pay lines to count each suggestion once."""
    amount = money(suggestion.amount.cents)
    if suggestion.sender == member:
        return h.dd(".pay")[f"Pay {name(suggestion.recipient)} {amount}"]
    return h.dd(".collect")[f"Collect {amount} from {name(suggestion.sender)}"]


def _details(version: AccountVersion, name: Names) -> h.Element:
    """Supply the personal header's balance label and absolute amount for replay rows."""
    account, visibility = version
    totals = _totals(account, include_share=True)
    cents = account.balance.cents
    label = "Your balance" if not cents else "You owe" if cents < 0 else "You can collect"
    return h.dl(
        ".item-detail",
        visibility,
        data_label=label if visibility else None,
        data_amount=money(abs(cents), fixed=True) if visibility else None,
    )[
        [(h.dt[label], h.dd[money(value)]) for label, value in totals.items()],
        [(h.dt["Suggestion"], _suggestion(t, account.member, name)) for t in account.suggestions],
    ]


def member_row(
    accounts: list[AccountVersion], name: Names, *, selected: Member | None = None
) -> h.Element:
    """Render one member's account versions. Set selected to fix a chapter's “You” label."""
    first, _ = accounts[0]
    member = first.member
    personal = None
    if selected is None or selected == member:
        personal = h.span(".muted", data_for=token(member) if selected is None else None)["You"]
    return h.details(data_account=token(member) if selected is None else None)[
        h.summary[
            h.span[person(member, name), personal],
            [h.strong(visibility)[balance_label(a.balance.cents)] for a, visibility in accounts],
        ],
        [_details(version, name) for version in accounts],
    ]


def members(state: Snapshot, name: Names, *, selected: Member) -> list[h.Element]:
    """Show one snapshot for all members from the chapter's selected perspective."""
    return [
        member_row([(member_account(state, m), {})], name, selected=selected)
        for m in state.balances
    ]


def account_comparison(stop: Stop, member: Member, name: Names) -> h.Element:
    """Compare a member's account before and after a chapter event.

    Include shares present on either side, totals nonzero on either
    side and the balance even when unchanged.
    """
    old, new = stop.before, stop.state

    def row(label: str, before: str, after: str) -> h.Element:
        return h.tr[h.th(scope="row")[label], h.td[before], h.td[after]]

    rows = []
    for key, current in new.expenses.items():
        previous = old.expenses.get(key)
        if member in current.shares or (previous and member in previous.shares):
            rows.append(
                row(
                    f"{record_label(key)} share",
                    amount_for(previous.shares, member) if previous else "—",
                    amount_for(current.shares, member),
                )
            )
    before = _totals(member_account(old, member), include_share=False)
    for label, amount in _totals(member_account(new, member), include_share=False).items():
        previous_amount = before.get(label, 0)
        if previous_amount or amount:
            rows.append(row(label, money(previous_amount), money(amount)))
    rows.append(
        row(
            "Balance",
            balance_label(old.balances[member].cents),
            balance_label(new.balances[member].cents),
        )
    )
    return h.table(".proof")[
        h.thead[h.tr[h.th[f"{name(member)}’s account"], h.th["Before"], h.th["Now"]]],
        h.tbody[rows],
    ]
