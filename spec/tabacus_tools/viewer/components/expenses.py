"""Show each bill's contributions, allocated shares and split at the selected event.

Read the bill and its weights from the same snapshot. Corrections to
a named split can change a bill's shares. History reuses allocation()
with the snapshot from the original receipt.
"""

from collections.abc import Iterator

import htpy as h

from casebook import AmountsByMember, DatedDefinition, ShareWeights
from casebook.reporting import Names
from casebook.results import ExpenseFacts, Snapshot

from .._formatting import amount_for, day_label, money, record_label, split_label
from .._timeline import Stop
from .common import proportions, token, versions


def _weights(bill: ExpenseFacts, state: Snapshot) -> ShareWeights:
    """Follow a named definition in this snapshot or use the bill's one-off weights."""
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
        return bill, tuple(bill.paid_by), tuple(bill.shares), tuple(weights.items())

    for first, until, _ in versions(stops, row_inputs):
        yield _expense(key, first, until, name)


def _shares(shares: AmountsByMember, name: Names) -> h.Element:
    parts = [(m, a.cents, money(a.cents)) for m, a in shares.items()]
    return h.span(".expense-row")[proportions(parts, name)]


def _split(bill: ExpenseFacts, state: Snapshot, name: Names) -> h.Fragment:
    split = bill.definition
    label = split_label(split, name) if split else "One-off"
    weights = _weights(bill, state)
    return h.fragment[
        h.div(".across")[h.span["Split"], h.span[label]],
        h.div(".across")[
            h.span["Weights"],
            h.span[split_label(weights, name)],
        ],
    ]


def allocation(key: str, bill: ExpenseFacts, name: Names) -> h.Element:
    """Show contributions and shares in share order, followed by payers without shares."""
    allocations = [
        h.tr[
            h.th(scope="row")[name(m)],
            h.td[amount_for(bill.paid_by, m)],
            h.td[amount_for(bill.shares, m)],
        ]
        for m in dict.fromkeys((*bill.shares, *bill.paid_by))
    ]
    return h.table(".allocation", aria_label=f"{record_label(key)} allocation")[
        h.thead[h.tr[h.th["Member"], h.th["Paid"], h.th["Share"]]],
        h.tbody[allocations],
    ]


def _expense(key: str, first: Stop, until: int | None, name: Names) -> h.Element:
    bill = first.state.expenses[key]
    label = record_label(key)
    members = dict.fromkeys((*bill.shares, *bill.paid_by))
    payers = ", ".join(map(name, bill.paid_by))
    return h.details(
        data_from=first.position, data_until=until, data_members=" ".join(map(token, members))
    )[
        h.summary[
            h.span[
                h.strong[label],
                h.span(".muted")[f"Paid by {payers} · {day_label(bill.day)}"],
            ],
            h.strong[money(bill.charge.cents)],
            _shares(bill.shares, name),
        ],
        h.div(".item-detail")[
            allocation(key, bill, name),
            _split(bill, first.state, name),
            h.div(".across.personal")[
                h.span["Your share"],
                [h.span(data_for=token(m))[amount_for(bill.shares, m)] for m in members],
            ],
        ],
    ]


def expenses(stops: list[Stop], name: Names) -> list[h.Element]:
    """Render each bill's versions together in final ledger order."""
    # Bills stay in the ledger at their original positions after a correction.
    return [row for key in stops[-1].state.expenses for row in _rows(key, stops, name)]
