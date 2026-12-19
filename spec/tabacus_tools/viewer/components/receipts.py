"""Compare the selected expense with an independently established receipt."""

import htpy as h

from casebook.results import ExpenseFacts

from .._formatting import Names, money, payer_label
from .._timeline import Destination


def _payers(bill: ExpenseFacts, name: Names) -> str:
    if len(bill.paid_by) == 1:
        return name(next(iter(bill.paid_by)))
    return payer_label(bill.paid_by, name)


def _same_payers(a: ExpenseFacts, b: ExpenseFacts) -> bool:
    # Member equality uses only the ID, which can be reused in another run.
    if {(m.id, m.name) for m in a.paid_by} != {(m.id, m.name) for m in b.paid_by}:
        return False
    return len(a.paid_by) == 1 or a.paid_by == b.paid_by


def _field(
    label: str, text: str, previous: str | None = None, *, differs: bool = False
) -> h.Element:
    return h.div(".bill-field")[
        h.span[label],
        h.strong(".bill-value")[
            h.fragment[
                h.span(".bill-hint")["Previously "],
                h.del_[previous],
                h.span(".bill-hint")[", now "],
            ]
            if previous is not None
            else None,
            h.span(class_="mismatch" if differs else None)[
                text,
                h.span(".bill-hint")[" (differs from receipt)"] if differs else None,
            ],
        ],
    ]


def receipt_scene(key: str, at: Destination, reference: Destination) -> h.Element:
    """Show only actual changes since the prior event and mismatches with the receipt."""
    state = at.stop.state
    name = Names(state)
    receipt = reference.stop.state.expenses[key]
    current = state.expenses[key]
    previous = at.stop.before.expenses.get(key)
    prior_payers = (
        _payers(previous, name) if previous and not _same_payers(current, previous) else None
    )
    prior_charge = (
        money(previous.charge.cents) if previous and previous.charge != current.charge else None
    )
    plan = [
        f"{name(t.sender)} → {name(t.recipient)} {money(t.amount.cents)}" for t in state.suggestions
    ]
    return h.div(".bill-scene")[
        h.div(".bill-pair")[
            h.div(".bill-paper")[
                h.h3(".caps")["Receipt"],
                _field("Paid by", _payers(receipt, Names(reference.stop.state))),
                _field("Total", money(receipt.charge.cents)),
            ],
            h.div(".bill-entry")[
                h.h3(".caps")["In Tabacus"],
                _field(
                    "Paid by",
                    _payers(current, name),
                    prior_payers,
                    differs=not _same_payers(current, receipt),
                ),
                _field(
                    "Total",
                    money(current.charge.cents),
                    prior_charge,
                    differs=current.charge != receipt.charge,
                ),
            ],
        ],
        h.div(".bill-plan")["Suggested · " + " · ".join(plan) if plan else "No payments suggested"],
    ]
