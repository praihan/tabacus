"""Preserve each attempt's receipt as it appeared at entry.

In examples/expenses.py, correcting the split changes Jo's electricity
share in the ledger. The original receipt still shows $30.

    Event                   Event 2 receipt    Current ledger
    2  Record electricity         $30                $30
    6  Correct the split          $30                $45

Opening a receipt leaves the replay at the selected event.
"""

from typing import assert_never

import htpy as h

from casebook.declaration.actions import Charge, CorrectExpense, CorrectTerms, DefineTerms, Pay
from casebook.reporting import Names
from casebook.results import AttemptResult, Rejected

from .._formatting import (
    contribution_label,
    day_label,
    event_title,
    money,
    payment_day,
    record_label,
    recorded_at,
    split_label,
    unchanged_reason,
)
from .._timeline import Stop
from .common import field, payment_details, plain
from .expenses import allocation
from .splits import agreement


def _expense(attempt: AttemptResult, action: Charge | CorrectExpense, name: Names) -> h.Fragment:
    """Show the allocation at entry or the proposed fields for an uncommitted edit."""
    key = action.expense.id
    previous = attempt.before.expenses.get(key)
    rows = [field(record_label(key), money(action.amount.cents))]
    if previous is not None:
        rows.append(field("Previous cost", money(previous.cost.cents)))
    if not attempt.committed:
        if action.contributions is not None:
            rows.append(
                field("Proposed contributions", contribution_label(action.contributions, name))
            )
        if action.split is not None:
            rows.append(field("Proposed split", split_label(action.split, name)))
        if isinstance(action, Charge):
            rows.append(field("Bill date", day_label(action.on)))
    else:
        bill = attempt.after.expenses[key]
        rows.extend(
            [
                allocation(key, bill, name),
                field("Bill date", day_label(bill.day)),
                field("Split at entry", split_label(bill.split, name)),
            ]
        )
    return h.fragment[rows]


def _terms(attempt: AttemptResult, action: DefineTerms | CorrectTerms, name: Names) -> h.Fragment:
    """Recover a correction's effective date from the preceding snapshot when available."""
    earlier = next(
        (d for d in attempt.before.definitions if d.definition == action.definition), None
    )
    day = action.on if isinstance(action, DefineTerms) else earlier.on if earlier else None
    label = "Corrected agreement" if earlier else "Agreement"
    if not attempt.committed:
        label = "Attempted change"
    return h.fragment[
        h.strong[split_label(action.definition, name)],
        h.div[
            "Original agreement",
            agreement(earlier.weights, name),
            field("Original weights", split_label(earlier.weights, name)),
        ]
        if earlier
        else None,
        h.div[label, agreement(action.weights, name)],
        field("Weights", split_label(action.weights, name)),
        field("Effective from", day_label(day)) if day else None,
    ]


def _receipt(attempt: AttemptResult, name: Names, identifier: str) -> h.Element:
    """Show who entered the edit and when. Explain any uncommitted attempt."""
    edit = attempt.edit
    committed = attempt.committed
    match edit.action:
        case Pay() as payment:
            body = h.fragment[
                field("Payment", money(payment.amount.cents)),
                payment_details(payment, name),
                field("Payment date", day_label(payment.on)),
            ]
        case Charge() | CorrectExpense():
            body = _expense(attempt, edit.action, name)
        case DefineTerms() | CorrectTerms():
            body = _terms(attempt, edit.action, name)
        case _:
            assert_never(edit.action)
    verb = "Recorded" if committed else "Tried"
    return h.div(".receipt", id=identifier, hidden=True)[
        body,
        None if committed else h.div(".reject")[unchanged_reason(attempt)],
        h.div(".date")[field(f"{verb} by {name(edit.recorder)}", recorded_at(edit.at))],
    ]


def _kind(attempt: AttemptResult) -> h.Element:
    if isinstance(attempt.observation, Rejected):
        return h.span(".reject")["Rejected"]
    if not attempt.committed:
        return h.span(".reject")["Trial only"]
    action = attempt.edit.action
    match action:
        case Charge():
            return h.span["Expense"]
        case Pay():
            return h.span[payment_day(action.kind, action.on)]
        case DefineTerms():
            return h.span["Agreement"]
        case CorrectExpense() | CorrectTerms():
            return h.span["Correction"]
        case _:
            assert_never(action)


def _moment(stop: Stop, focus: Stop | None, name: Names, failed: bool) -> h.Element:
    attempt = stop.attempt
    title = event_title(stop, name)
    position = stop.position
    identifier = f"receipt-{position}"
    return h.div(".moment")[
        h.button(
            type="button",
            class_="event" if attempt else "event start",
            data_position=position,
        )[
            h.span(".number")[position],
            h.span[
                h.span(".action")[title],
                h.span(".meta")[
                    recorded_at(attempt.edit.at) if attempt else None,
                    _kind(attempt) if attempt else None,
                    h.span["Setup"] if attempt and attempt.location.phase == "fixture" else None,
                    h.span(".focus-tag")["Review focus"] if stop is focus else None,
                    h.span["Casebook note"] if stop.commentary and stop is not focus else None,
                    h.span(".reject")["Failed expectation"] if failed else None,
                    h.span(".later")["Later"] if attempt else None,
                ]
                if attempt or failed
                else None,
            ],
        ],
        h.button(
            ".show-detail",
            type="button",
            data_receipt=position,
            aria_controls=identifier,
            aria_expanded="false",
            aria_label=f"Details for {title}",
        )["Details"]
        if attempt
        else None,
        _receipt(attempt, name, identifier) if attempt else None,
    ]


def history(stops: list[Stop], focus: Stop | None, name: Names, *, failed: bool) -> h.Element:
    """List one Circle's events in recording order, starting at event zero.

    Set failed=True to mark the final event. A failed check has no event
    of its own and can occur before the first edit.
    """
    return h.section(aria_label="Story in recording order")[
        h.div(".across.heading")[
            h.h2[plain(stops[0].state.name)], h.span(".muted")["Recording order"]
        ],
        h.div(".story")[
            [_moment(stop, focus, name, failed and stop is stops[-1]) for stop in stops]
        ],
    ]
