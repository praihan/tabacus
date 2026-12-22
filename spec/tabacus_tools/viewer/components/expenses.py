"""Show each bill's contributions, allocated shares and split at the selected event.

Read the bill and its agreement from the same snapshot. Corrections to
a named split can change a bill's shares. History reuses allocation()
with the snapshot from the original receipt.
"""

from collections.abc import Iterator

import htpy as h

from casebook import AmountsByMember, DatedDefinition, ExactShares, Member, ShareWeights
from casebook.declaration.actions import Charge
from casebook.reporting import Names
from casebook.results import ExpenseFacts, Snapshot

from .._formatting import (
    amount_for,
    contribution_label,
    day_label,
    money,
    record_label,
    split_label,
)
from .._timeline import Stop
from .common import field, proportions, token, tokens, versions


def _weights(bill: ExpenseFacts, state: Snapshot) -> ShareWeights | None:
    """Only proportional splits have weights. Read named weights from this snapshot."""
    if isinstance(bill.split, ExactShares):
        return None
    if isinstance(bill.split, DatedDefinition):
        return next(d.weights for d in state.definitions if d.definition == bill.split)
    return bill.split


def _rows(key: str, stops: list[Stop], name: Names) -> Iterator[h.Element]:
    """Yield a new row whenever the displayed breakdown changes."""

    def row_inputs(stop: Stop) -> tuple[object, ...] | None:
        bill = stop.state.expenses.get(key)
        if bill is None:
            return None
        weights = _weights(bill, stop.state)
        # Mapping equality ignores display order. Weights can change without moving a cent.
        terms = tuple(weights.items()) if weights is not None else None
        return bill, tuple(bill.contributions), tuple(bill.shares), terms

    for first, until, _ in versions(stops, row_inputs):
        yield _expense(key, first, until, name)


def _shares(shares: AmountsByMember, name: Names) -> h.Element:
    parts = [(m, a.cents, money(a.cents)) for m, a in shares.items()]
    return h.span(".expense-row")[proportions(parts, name)]


def _participants(bill: ExpenseFacts) -> list[Member]:
    """Keep share order, then include any contributors without a share."""
    return list(bill.shares) + [m for m in bill.contributions if m not in bill.shares]


def allocation(key: str, bill: ExpenseFacts, name: Names) -> h.Element:
    """Show each participant's contribution and share side by side."""
    allocations = [
        h.tr[
            h.th(scope="row")[name(m)],
            h.td[amount_for(bill.contributions, m)],
            h.td[amount_for(bill.shares, m)],
        ]
        for m in _participants(bill)
    ]
    return h.table(".allocation", aria_label=f"{record_label(key)} allocation")[
        h.thead[h.tr[h.th["Member"], h.th["Contribution"], h.th["Share"]]],
        h.tbody[allocations],
    ]


def _expense(key: str, first: Stop, until: int | None, name: Names) -> h.Element:
    bill = first.state.expenses[key]
    label = record_label(key)
    members = _participants(bill)
    if len(bill.contributions) == 1:
        summary = f"Paid by {name(next(iter(bill.contributions)))}"
    else:
        summary = f"Contributions · {contribution_label(bill.contributions, name)}"
    weights = _weights(bill, first.state)
    split = split_label(bill.definition, name) if bill.definition else "One-off"
    return h.details(data_from=first.position, data_until=until, data_members=tokens(members))[
        h.summary[
            h.span[
                h.strong[label],
                h.span(".muted")[f"{summary} · {day_label(bill.day)}"],
            ],
            h.strong[money(bill.cost.cents)],
            _shares(bill.shares, name),
        ],
        h.div(".item-detail")[
            allocation(key, bill, name),
            field("Split", split if weights is not None else "One-off · By exact amount"),
            field("Weights", split_label(weights, name)) if weights is not None else None,
            h.div(".across.personal")[
                h.span["Your share"],
                [h.span(data_for=token(m))[amount_for(bill.shares, m)] for m in members],
            ],
        ],
    ]


def expenses(stops: list[Stop], name: Names) -> list[h.Element]:
    """Use creation order so deleted bills remain visible at earlier stops."""
    return [
        row
        for edit in stops[-1].state.history
        if isinstance(edit.action, Charge)
        for row in _rows(edit.action.expense.id, stops, name)
    ]
