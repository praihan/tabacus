"""Member accounts shared by the ledger, before-and-after tables and chapters."""

from collections.abc import Iterator

import htpy as h

from casebook import Member, Transfer
from casebook.reporting import Names
from casebook.results import Snapshot

from .._changes import MemberAccount, member_account
from .._formatting import amount_for, balance_label, money, record_label
from .._timeline import Stop
from .common import person, token, versions

type AccountVersion = tuple[MemberAccount, dict[str, int | None]]
"""One account and the visibility attributes for its header, balance and details."""


def _totals(account: MemberAccount, *, include_share: bool) -> dict[str, int]:
    """The comparison already lists shares bill by bill."""
    totals = {"Paid for expenses": account.paid}
    if include_share:
        totals["Share of expenses"] = account.share
    totals["Sent to members"] = account.sent
    totals["Received from members"] = account.received
    return totals


def account_versions(stops: list[Stop], member: Member) -> Iterator[AccountVersion]:
    """Start with the initial account and emit a version whenever its facts change."""
    for first, until, account in versions(stops, lambda s: member_account(s.state, member)):
        if until == first.position + 1 or first is stops[-1]:
            yield account, {"data-at": first.position}
        else:
            yield account, {"data-from": first.position, "data-until": until}


def _suggestion(transfer: Transfer, member: Member, name: Names) -> h.Element:
    amount = money(transfer.amount.cents)
    if transfer.sender == member:
        return h.dd(".pay")[f"Pay {name(transfer.recipient)} {amount}"]
    return h.dd(".collect")[f"Collect {amount} from {name(transfer.sender)}"]


def _details(version: AccountVersion, name: Names) -> h.Element:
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
    """Render one identity with a balance and details for each version of that account."""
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
    """A chapter fixes the perspective and shows one unconditional version per member."""
    return [
        member_row([(member_account(state, m), {})], name, selected=selected)
        for m in state.balances
    ]


def account_comparison(stop: Stop, member: Member, name: Names) -> h.Element:
    """Show the full account at a chapter's event, including unchanged shares."""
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
        if before[label] or amount:
            rows.append(row(label, money(before[label]), money(amount)))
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
