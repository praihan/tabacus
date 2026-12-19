"""Casebook's verdicts and original observations at the current stop."""

from typing import assert_never

import htpy as h

from casebook import CalendarDate, DatedDefinition, Member, Money, RecordedAction, Transfer
from casebook.declaration import expectations as checks
from casebook.declaration.actions import Charge, CorrectCharge, CorrectTerms, DefineTerms, Pay
from casebook.results import (
    Accepted,
    CheckResult,
    Fact,
    Missing,
    Recording,
    RunResult,
    StepResult,
    UnrecordableEdit,
)

from .._formatting import (
    Names,
    balance_label,
    day_label,
    money,
    payer_label,
    record_label,
    recorded_at,
    split_label,
    unchanged_reason,
)
from .._timeline import Stop
from .common import plain


def _edit(entry: RecordedAction | UnrecordableEdit, name: Names) -> str:
    edit = entry.edit if isinstance(entry, UnrecordableEdit) else entry
    match edit.action:
        case Pay() as a:
            text = f"Payment {a.id} · {name(a.sender)} pays {name(a.recipient)} {money(a.amount.cents)} · {day_label(a.on)}"
        case Charge() as a:
            text = (
                f"Expense {a.expense.id} · {money(a.amount.cents)} · {day_label(a.on)}"
                f" · Paid by {payer_label(a.paid_by, name)} · {split_label(a.split, name)}"
            )
        case CorrectCharge() as a:
            text = f"Correct {a.expense.id} · {money(a.amount.cents)}"
            if a.paid_by is not None:
                text += f" · Paid by {payer_label(a.paid_by, name)}"
        case DefineTerms() | CorrectTerms():
            a = edit.action
            operation = (
                f"Define from {day_label(a.on)}" if isinstance(a, DefineTerms) else "Correct"
            )
            text = f"{operation} · {a.definition.split_id} · {a.definition.id} · {split_label(a.weights, name)}"
        case _:
            assert_never(edit.action)
    text += f" · Recorded by {name(edit.recorder)} on {recorded_at(edit.at)}"
    if isinstance(entry, UnrecordableEdit):
        text += f" · Invalid edit · {entry.reason}"
    return text


def _label(check: checks.Check, name: Names) -> str:
    match check:
        case checks.BalanceEquals(member):
            return name(member)
        case checks.EveryoneSettled() | checks.BalancesEqual():
            return "Group balances"
        case checks.SharesEqual(bill):
            return f"{record_label(bill.id)} shares"
        case checks.ContributionsEqual(bill):
            return f"{record_label(bill.id)} paid by"
        case checks.UsesDefinition(bill):
            return f"{record_label(bill.id)} split"
        case checks.PaymentCountEquals() | checks.PaymentTotalEquals():
            label = (
                "Payment count"
                if isinstance(check, checks.PaymentCountEquals)
                else "Gross payment total"
            )
            if check.sender:
                label += f" from {name(check.sender)}"
            if check.recipient:
                label += f" to {name(check.recipient)}"
            if check.after:
                label += f" after “{check.after.id}”"
            return label
        case checks.PaymentAmount(payment):
            return f"{record_label(payment.id)} amount"
        case checks.PaymentDate(payment):
            return f"{record_label(payment.id)} payment date"
        case checks.PaymentRecorder(payment) | checks.PaymentRecording(payment):
            return f"{record_label(payment.id)} recorded by"
        case checks.SuggestionsEqual():
            return "Suggested payments"
        case checks.EditCountEquals():
            return "Accepted entries"
        case checks.HistoryEquals():
            return "Accepted history"
        case _:
            assert_never(check)


def _value(value: Fact | Missing, check: checks.Check, name: Names) -> str:
    match value:
        case Missing(subject):
            return f"No record for {subject}"
        case None:
            return "One-off split"
        case Money():
            return (
                balance_label(value.cents)
                if isinstance(check, checks.BalanceEquals)
                else money(value.cents)
            )
        case int():
            return str(value)
        case Member():
            return name(value)
        case CalendarDate():
            return day_label(value)
        case Recording():
            return f"{name(value.member)} on {recorded_at(value.at)}"
        case DatedDefinition():
            return split_label(value, name)
        case frozendict():
            amount = (
                balance_label
                if isinstance(check, (checks.BalancesEqual, checks.EveryoneSettled))
                else money
            )
            return ", ".join(f"{name(m)} · {amount(v.cents)}" for m, v in value.items()) or "None"
        case tuple():
            lines = []
            for number, entry in enumerate(value, 1):
                if isinstance(entry, Transfer):
                    lines.append(
                        f"{name(entry.sender)} pays {name(entry.recipient)} {money(entry.amount.cents)}"
                    )
                else:
                    lines.append(f"{number}. {_edit(entry, name)}")
            return " • ".join(lines) or "None"
        case _:
            assert_never(value)


def _comparison(result: CheckResult, name: Names) -> list[str]:
    check, expected, actual = result.checked
    if result.passed:
        if isinstance(check, checks.HistoryEquals):
            return [f"Accepted history matches in order ({len(check.actions)} entries)."]
        if isinstance(check, checks.EveryoneSettled):
            return ["Everyone is settled."]
        return [f"{_label(check, name)} · {_value(actual, check, name)}"]
    return [
        _label(check, name),
        f"Expected · {_value(expected, check, name)}",
        f"Observed · {_value(actual, check, name)}",
    ]


def check_text(result: StepResult, name: Names) -> list[str]:
    """Display both sides of a failure. The runner alone decides whether the check passed."""
    if isinstance(result, CheckResult):
        return _comparison(result, name)
    if result.passed:
        return [f"Rejected as expected · {unchanged_reason(result)}"]
    expected = (
        f"Rejection · {result.step.because}"
        if isinstance(result.step, checks.Rejects)
        else "Acceptance"
    )
    observed = (
        "Accepted during the trial. No edit was committed."
        if isinstance(result.observation, Accepted)
        else f"Rejection · {result.observation.reason}"
    )
    return [f"Expected · {expected}", f"Observed · {observed}"]


def _check(result: StepResult, name: Names) -> h.Element:
    location = result.location
    source = f"Setup · {location.story_id}" if location.phase == "fixture" else "Scenario"
    return h.div(".check")[
        h.div(".muted")[
            h.span(".pass")["✓ Passed"] if result.passed else h.span(".reject")["Failed"],
            f"{source} · step {location.number}",
        ],
        [h.div[plain(text)] for text in check_text(result, name)],
    ]


def _count(stop: Stop) -> h.Element:
    count = len(stop.checks)
    failed = sum(not check.passed for check in stop.checks)
    if failed:
        text = f"{failed} of {count} failed"
    elif count:
        text = f"{count} {'check' if count == 1 else 'checks'} passed"
    else:
        text = "No checks at this event"
    return h.span(data_at=stop.position, class_="reject" if failed else None)[text]


def inspector(run: RunResult, stops: list[Stop], name: Names) -> h.Element:
    """Keep the disclosure open when navigating between local events and their checks."""
    return h.details("#inspector.toolbox")[
        h.summary[h.span["Debug toolbox"], h.span[[_count(s) for s in stops]]],
        h.div("#checks")[
            [
                h.div(".checks", data_at=s.position)[
                    h.strong[
                        "Casebook checks · ",
                        f"Event {s.position}" if s.position else "Starting balances",
                    ],
                    [_check(result, name) for result in s.checks],
                ]
                for s in stops
            ],
            h.div(".muted")[plain(run.title), h.div[plain(run.story_id)]],
        ],
    ]
