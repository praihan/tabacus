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

from casebook import DatedDefinition, ExpenseRef, Payment
from casebook.declaration.actions import (
    KEEP_NOTE,
    Charge,
    CorrectExpense,
    CorrectPayment,
    CorrectTerms,
    DefineTerms,
    Delete,
    Pay,
)
from casebook.reporting import Names
from casebook.results import AttemptResult, PaymentFacts, Rejected

from .._formatting import (
    contribution_label,
    day_label,
    deletion_label,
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
    amount = action.amount
    if amount is None and previous is not None:
        amount = previous.cost
    rows = [field(record_label(key), money(amount.cents) if amount is not None else "—")]
    if previous is not None and action.amount is not None:
        rows.append(field("Previous cost", money(previous.cost.cents)))
    if previous is not None and isinstance(action, CorrectExpense) and action.on is not None:
        rows.append(field("Previous date", day_label(previous.day)))
    if not attempt.committed:
        if action.contributions is not None:
            rows.append(
                field("Proposed contributions", contribution_label(action.contributions, name))
            )
        if action.split is not None:
            rows.append(field("Proposed split", split_label(action.split, name)))
        if isinstance(action, Charge):
            rows.append(field("Bill date", day_label(action.on)))
        elif action.on is not None:
            rows.append(field("Proposed date", day_label(action.on)))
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
    """Use the prior agreement for any fields omitted from the proposal."""
    earlier = next(
        (d for d in attempt.before.definitions if d.definition == action.definition), None
    )
    day, weights = action.on, action.weights
    if earlier:
        if day is None:
            day = earlier.on
        if weights is None:
            weights = earlier.weights
    label = "Corrected agreement" if earlier else "Agreement"
    if not attempt.committed:
        label = "Attempted change"
    return h.fragment[
        h.strong[split_label(action.definition, name)],
        h.div[
            "Original agreement",
            agreement(earlier.weights, name),
            field("Original weights", split_label(earlier.weights, name)),
            field("Previous start", day_label(earlier.on)) if day != earlier.on else None,
        ]
        if earlier
        else None,
        h.div[label, agreement(weights, name)] if weights is not None else None,
        field("Weights", split_label(weights, name)) if weights is not None else None,
        field("Effective from", day_label(day)) if day else None,
    ]


def _payment(label: str, payment: Pay | PaymentFacts, name: Names) -> h.Fragment:
    day = payment.on if isinstance(payment, Pay) else payment.day
    return h.fragment[
        field(label, money(payment.amount.cents)),
        payment_details(payment, name),
        field("Payment date", day_label(day)),
    ]


def _original_recording(payment: PaymentFacts, name: Names) -> h.Element:
    recording = payment.recording
    return field(f"Originally recorded by {name(recording.member)}", recorded_at(recording.at))


def _correction(attempt: AttemptResult, action: CorrectPayment, name: Names) -> h.Fragment:
    """Show both saved versions or only the fields supplied in an unsuccessful proposal."""
    key = action.payment.id
    rows = [field("Payment", key)]
    if previous := attempt.before.payments.get(key):
        rows.append(_original_recording(previous, name))
        rows.append(_payment("Previous payment", previous, name))
    if attempt.committed:
        rows.append(_payment("Corrected payment", attempt.after.payments[key], name))
    else:
        if action.amount is not None:
            rows.append(field("Proposed amount", money(action.amount.cents)))
        if action.sender is not None:
            rows.append(field("Proposed sender", name(action.sender)))
        if action.recipient is not None:
            rows.append(field("Proposed recipient", name(action.recipient)))
        if action.on is not None:
            rows.append(field("Proposed date", day_label(action.on)))
        if action.kind is not None:
            rows.append(field("Proposed kind", action.kind.name.capitalize()))
        if action.note is not KEEP_NOTE:
            rows.append(
                field("Proposed note", "Clear note" if action.note is None else action.note)
            )
    return h.fragment[rows]


def _deletion(attempt: AttemptResult, action: Delete, name: Names) -> h.Fragment:
    """Identify the requested entry even if it was already deleted or never existed."""
    before = attempt.before
    rows = [field("Entry", deletion_label(action))]
    match action.entry:
        case ExpenseRef() as expense:
            if bill := before.expenses.get(expense.id):
                rows.extend(
                    [
                        field("Cost", money(bill.cost.cents)),
                        field("Bill date", day_label(bill.day)),
                        allocation(expense.id, bill, name),
                        field("Split", split_label(bill.split, name)),
                    ]
                )
        case Payment() as ref:
            if payment := before.payments.get(ref.id):
                rows.append(_original_recording(payment, name))
                rows.append(_payment("Payment", payment, name))
        case DatedDefinition() as definition:
            if terms := next((d for d in before.definitions if d.definition == definition), None):
                rows.extend(
                    [
                        field("Effective from", day_label(terms.on)),
                        field("Weights", split_label(terms.weights, name)),
                    ]
                )
        case _:
            assert_never(action.entry)
    return h.fragment[rows]


def _receipt(attempt: AttemptResult, name: Names, identifier: str) -> h.Element:
    """Show who entered the edit and when. Explain any uncommitted attempt."""
    edit = attempt.edit
    committed = attempt.committed
    match edit.action:
        case Pay() as payment:
            body = _payment("Payment", payment, name)
        case CorrectPayment():
            body = _correction(attempt, edit.action, name)
        case Delete():
            body = _deletion(attempt, edit.action, name)
        case Charge() | CorrectExpense():
            body = _expense(attempt, edit.action, name)
        case DefineTerms() | CorrectTerms():
            body = _terms(attempt, edit.action, name)
        case _:
            assert_never(edit.action)
    verb = "Recorded" if committed else "Tried"
    if committed and isinstance(edit.action, Delete):
        verb = "Deleted"
    elif committed and isinstance(edit.action, (CorrectExpense, CorrectPayment, CorrectTerms)):
        verb = "Corrected"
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
        case Delete():
            return h.span["Deletion"]
        case CorrectExpense() | CorrectPayment() | CorrectTerms():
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
                    h.span["Casebook commentary"]
                    if stop.commentary and stop is not focus
                    else None,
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
