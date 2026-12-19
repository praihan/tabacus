"""Events in recording order. Receipts always describe the event that created them."""

from typing import assert_never

import htpy as h

from casebook.declaration.actions import Charge, CorrectCharge, CorrectTerms, DefineTerms, Pay
from casebook.reporting import Names
from casebook.results import AttemptResult, Rejected

from .._formatting import (
    day_label,
    event_title,
    money,
    payer_label,
    record_label,
    recorded_action,
    recorded_at,
    split_label,
    unchanged_reason,
)
from .._timeline import Stop
from .common import field, payment_route, plain
from .expenses import allocation
from .splits import agreement


def _expense(attempt: AttemptResult, action: Charge | CorrectCharge, name: Names) -> h.Fragment:
    key = action.expense.id
    previous = attempt.before.expenses.get(key)
    rows = [field(record_label(key), money(action.amount.cents))]
    if previous is not None:
        rows.append(field("Previous charge", money(previous.charge.cents)))
    if attempt.before is attempt.after:
        if action.paid_by is not None:
            rows.append(field("Proposed payer", payer_label(action.paid_by, name)))
        if isinstance(action, Charge):
            rows.append(field("Proposed split", split_label(action.split, name)))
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
    earlier = next(
        (d for d in attempt.before.definitions if d.definition == action.definition), None
    )
    day = action.on if isinstance(action, DefineTerms) else earlier.on if earlier else None
    label = "Corrected agreement" if earlier else "Agreement"
    if attempt.before is attempt.after:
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
    edit = recorded_action(attempt)
    committed = attempt.after is not attempt.before
    match edit.action:
        case Pay() as payment:
            body = h.fragment[
                field("Payment", money(payment.amount.cents)),
                payment_route(payment.sender, payment.recipient, name),
                field("Money sent" if committed else "Payment date", day_label(payment.on)),
            ]
        case Charge() | CorrectCharge():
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
    if attempt.before is attempt.after:
        return h.span(".reject")["Trial only"]
    action = attempt.observation.edit.action
    match action:
        case Charge():
            return h.span["Expense"]
        case Pay():
            return h.span[f"Paid {day_label(action.on)}"]
        case DefineTerms():
            return h.span["Agreement"]
        case CorrectCharge() | CorrectTerms():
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
                    recorded_at(recorded_action(attempt).at) if attempt else None,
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
    """Give each attempt a local position and a separate disclosure control."""
    return h.section(aria_label="Story in recording order")[
        h.div(".across.heading")[
            h.h2[plain(stops[0].state.name)], h.span(".muted")["Recording order"]
        ],
        h.div(".story")[
            [_moment(stop, focus, name, failed and stop is stops[-1]) for stop in stops]
        ],
    ]
