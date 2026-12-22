"""Shared components and event ranges for the offline replay.

Each component chooses which inputs must stay equal for the browser
to reuse a row across consecutive events.

    Event          0    1    2    3    4    5    6
    Jo's share     —    —   $30  $30  $30  $30  $45
    Row versions             └──── [2, 6) ───┘  [6, …)

See versions() and assets/viewer.js for range selection.
"""

from collections.abc import Callable, Iterable, Iterator
from itertools import groupby

import htpy as h

from casebook import Member, PaymentKind, SuggestedPayment
from casebook.declaration.actions import Pay
from casebook.reporting import Names
from casebook.results import PaymentFacts, Snapshot

from .._formatting import money
from .._timeline import Stop


def versions[T](
    stops: list[Stop], row_inputs: Callable[[Stop], T | None]
) -> Iterator[tuple[Stop, int | None, T]]:
    """Yield (first stop, exclusive end, inputs) for each row version.

    Supply one Circle's stops in event order. A None result from
    row_inputs marks an absent row and ends the previous version.
    A None end includes the final event.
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
    """Show (member, size, label) entries in recorded order.

    Zero sizes keep their labels. Any negative size hides the entire bar.
    """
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
    """Return ordinary text so htpy escapes even a string marked as trusted HTML."""
    return str(value)


def token(member: Member | None) -> str:
    """Use 'group' or a prefixed ID string to avoid JavaScript rounding large member IDs."""
    return f"m{member.id}" if member else "group"


def tokens(members: Iterable[Member]) -> str:
    """Encode a member list for the browser's space-separated data attributes."""
    return " ".join(map(token, members))


def person(member: Member, name: Names) -> h.Element:
    """Pair a Circle-local label with a decorative initial."""
    label = name(member)
    return h.span(".together")[
        h.span(class_=f"avatar a{abs(member.id) % 4}", aria_hidden="true")[label[:1].upper()],
        label,
    ]


def route(suggestion: SuggestedPayment, name: Names) -> h.Element:
    """Show a single suggested payment from sender to recipient."""
    return h.div(".route")[
        person(suggestion.sender, name),
        h.span["→"],
        person(suggestion.recipient, name),
        h.strong[money(suggestion.amount.cents)],
    ]


def payment_details(payment: Pay | PaymentFacts, name: Names) -> h.Fragment:
    """Show the parties and the member's note in both the receipt and the ledger."""
    if payment.kind is PaymentKind.FORGIVENESS:
        parties = h.fragment[
            field("Debt forgiven for", name(payment.sender)),
            field("Forgiven by", name(payment.recipient)),
        ]
    else:
        parties = h.div(".transfer")[
            h.div(".transfer-party")[h.span(".muted")["From"], person(payment.sender, name)],
            h.span["→"],
            h.div(".transfer-party")[h.span(".muted")["To"], person(payment.recipient, name)],
        ]
    return h.fragment[
        parties,
        field("Payment note", payment.note) if payment.note is not None else None,
    ]


def suggested_routes(state: Snapshot, name: Names, heading: str) -> h.Element:
    """List suggested payments in plan order, including an explicit empty plan."""
    return h.div(".pairing")[
        h.h3[heading],
        [route(t, name) for t in state.suggestions] or h.div(".muted")["No payments suggested"],
    ]
