"""Small pieces shared by the ledger, explanation and chapter illustrations."""

from collections.abc import Callable, Iterator
from itertools import groupby

import htpy as h

from casebook import Member, Transfer
from casebook.reporting import Names
from casebook.results import Snapshot

from .._changes import MemberAccount
from .._formatting import money
from .._timeline import Stop


def versions[T](
    stops: list[Stop], row_inputs: Callable[[Stop], T | None]
) -> Iterator[tuple[Stop, int | None, T]]:
    """Yield the first stop, exclusive end and shared inputs of each consecutive version.

    A missing row ends the previous version. The last version can stay open-ended.
    """
    for inputs, group in groupby(stops, key=row_inputs):
        if inputs is None:
            continue
        span = list(group)
        first, last = span[0], span[-1]
        until = None if last is stops[-1] else last.position + 1
        yield first, until, inputs


def field(label: str, value: str) -> h.Element:
    """Lay out a plain label and value in a receipt or ledger."""
    return h.div(".across")[h.span[plain(label)], h.span[plain(value)]]


def proportions(parts: list[tuple[Member, int, str]], name: Names) -> h.Element:
    """Keep exact labels when a zero total or invalid proposed split precludes a bar."""
    drawable = all(value >= 0 for _, value, _ in parts)
    bars, labels = [], []
    for member, value, label in parts:
        color = f"series-{abs(member.id) % 4}"
        if drawable and value:
            bars.append(h.span(class_=color, style=f"flex-grow:{value}"))
        labels.append(h.span(class_=f"key {color}")[name(member), " ", label])
    return h.span(".ratio")[
        h.span(".share-bar", aria_hidden="true")[bars] if bars else None,
        h.span(".planline")[labels],
    ]


def plain(value: str) -> str:
    """Strip any HTML trust marker a caller's string subclass might carry."""
    return str(value)


def token(member: Member | None) -> str:
    """Produce an opaque selection token. Member IDs never pass through JS numbers."""
    return f"m{member.id}" if member else "group"


def person(member: Member, name: Names) -> h.Element:
    """Pair a Circle-local label with a decorative initial."""
    label = name(member)
    return h.span(".together")[
        h.span(class_=f"avatar a{abs(member.id) % 4}", aria_hidden="true")[label[:1].upper()],
        label,
    ]


def instructions(account: MemberAccount, name: Names) -> list[str]:
    """Present the recorded suggestions from one member's perspective."""
    return [
        f"Pay {name(t.recipient)} {money(t.amount.cents)}"
        if t.sender == account.member
        else f"Collect {money(t.amount.cents)} from {name(t.sender)}"
        for t in account.suggestions
    ]


def route(transfer: Transfer, name: Names) -> h.Element:
    """Show a single suggested transfer from sender to recipient."""
    return h.div(".route")[
        person(transfer.sender, name),
        h.span["→"],
        person(transfer.recipient, name),
        h.strong[money(transfer.amount.cents)],
    ]


def payment_route(sender: Member, recipient: Member, name: Names) -> h.Element:
    """Keep the two parties distinct from the recorder."""
    return h.div(".transfer")[
        h.div(".transfer-party")[h.span(".muted")["From"], person(sender, name)],
        h.span["→"],
        h.div(".transfer-party")[h.span(".muted")["To"], person(recipient, name)],
    ]


def suggested_routes(state: Snapshot, name: Names, heading: str) -> h.Element:
    """List every recorded transfer in plan order."""
    return h.div(".pairing")[
        h.h3[heading],
        [route(t, name) for t in state.suggestions] or h.div(".muted")["No payments suggested"],
    ]
