"""Human-readable pytest trace built entirely from a completed run."""

from collections.abc import Mapping
from typing import assert_never

from tabacus_rules.dates import CalendarDate, Instant

from ..declaration import actions
from ..declaration import expectations as s
from ..declaration import vocabulary as v
from ..declaration.amounts import Money
from ..results import (
    Accepted,
    AttemptResult,
    CheckResult,
    Missing,
    Recording,
    Rejected,
    RunResult,
    StepResult,
    UnrecordableEdit,
)


def _money(amount: Money) -> str:
    units, coins = divmod(abs(amount.cents), 100)
    sign = "-" if amount.cents < 0 else ""
    return f"{sign}${units:,}.{coins:02d}"


def _position(amount: Money) -> str:
    if amount.cents == 0:
        return "is settled"
    if amount.cents < 0:
        return f"owes {_money(Money(cents=-amount.cents))}"
    return f"can collect {_money(amount)}"


def _amounts(values: Mapping[v.Member, Money]) -> str:
    return ", ".join(f"{m.name} {_money(values[m])}" for m in sorted(values, key=lambda m: m.id))


def _payer_text(payers: v.Payers) -> str:
    match payers:
        case v.Member(name=name):
            return name
        case Mapping():
            return _amounts(payers)
        case _:
            assert_never(payers)


def _action(edit: actions.RecordedAction) -> str:
    action = edit.action
    match action:
        case actions.Pay():
            detail = f"{action.id}: {action.sender.name} to {action.recipient.name}, {_money(action.amount)} on {_value(action.on)}"
        case actions.Charge():
            detail = (
                f"{action.expense.id}: charge {_money(action.amount)} on {_value(action.on)}, "
                f"paid by {_payer_text(action.paid_by)}, split {_value(action.split)}"
            )
        case actions.CorrectCharge():
            detail = f"{action.expense.id}: correct charge to {_money(action.amount)}"
            if action.paid_by is not None:
                detail += f", paid by {_payer_text(action.paid_by)}"
        case actions.DefineTerms():
            detail = f"{action.definition.split_id}: define {action.definition.id} from {_value(action.on)}, weights {_value(action.weights)}"
        case actions.CorrectTerms():
            detail = f"{_value(action.definition)}: correct weights to {_value(action.weights)}"
        case _:
            assert_never(action)
    return f"{detail} (recorder {edit.recorder.name}, {_value(edit.at)})"


def _value(value: object) -> str:
    match value:
        case CalendarDate():
            return value.value.isoformat()
        case Instant():
            return value.value.isoformat().replace("+00:00", "Z")
        case Money():
            return _money(value)
        case v.NamedSplit():
            return value.id
        case v.DatedDefinition():
            return f"{value.split_id}/{value.id}"
        case v.Member():
            return value.name
        case Recording():
            return f"{value.member.name} at {_value(value.at)}"
        case Missing():
            return f"missing {value.subject!r}"
        case v.Transfer():
            return f"{value.sender.name} to {value.recipient.name} {_money(value.amount)}"
        case UnrecordableEdit():
            return f"{_action(value.edit)} (invalid edit: {value.reason})"
        case actions.RecordedAction():
            return _action(value)
        case tuple():
            return ", ".join(_value(item) for item in value) or "(none)"
        case Mapping():
            return ", ".join(f"{_value(k)} {_value(vv)}" for k, vv in value.items()) or "(none)"
        case _:
            return str(value)


def _payment_label(label: str, step: s.PaymentCountEquals | s.PaymentTotalEquals) -> str:
    if step.sender is not None:
        label += f" from {step.sender.name}"
    if step.recipient is not None:
        label += f" to {step.recipient.name}"
    if step.after is not None:
        label += f" after {step.after.id!r}"
    return label


def _label(step: s.Check) -> str:
    match step:
        case s.BalanceEquals(member, _):
            return f"{member.name}'s balance"
        case s.BalancesEqual() | s.EveryoneSettled():
            return "Group balances"
        case s.SuggestionsEqual():
            return "Suggested payments"
        case s.HistoryEquals():
            return "Edit history"
        case s.EditCountEquals():
            return "Edit count"
        case s.SharesEqual(expense, _):
            return f"{expense.id} shares"
        case s.ContributionsEqual(expense, _):
            return f"{expense.id} contributions"
        case s.UsesDefinition(expense, _):
            return f"{expense.id} split definition"
        case s.PaymentCountEquals():
            return _payment_label("Payment count", step)
        case s.PaymentTotalEquals():
            return _payment_label("Gross payment total", step)
        case s.PaymentAmount(payment, _):
            return f"{payment.id} amount"
        case s.PaymentDate(payment, _):
            return f"{payment.id} payment date"
        case s.PaymentRecorder(payment, _) | s.PaymentRecording(payment, _, _):
            return f"{payment.id} recorder"
        case _:
            assert_never(step)


def _describe(result: StepResult) -> str:
    match result:
        case AttemptResult():
            return _describe_attempt(result)
        case CheckResult():
            return _describe_check(result)
        case _:
            assert_never(result)


def _describe_attempt(result: AttemptResult) -> str:
    outcome = result.step, result.observation
    match outcome:
        case s.Rejects(attempt, because), Accepted():
            return f"{_action(attempt)} — expected rejection ({because}), accepted"
        case s.Rejects(attempt, because), Rejected(reason):
            if result.passed:
                return f"{_action(attempt)} — rejected as expected. {reason}"
            return (
                f"{_action(attempt)} — expected rejection ({because}), "
                f"observed rejection ({reason})"
            )
        case actions.RecordedAction(), Accepted(edit):
            return _action(edit)
        case actions.RecordedAction() as step, Rejected(reason):
            return f"{_action(step)} — rejected. {reason}"
        case _:
            assert_never(outcome)


def _describe_check(result: CheckResult) -> str:
    match result.step:
        case s.BalanceEquals(member, amount):
            return _describe_balance(result, member, amount)
        case s.EveryoneSettled():
            return _describe_settlement(result)
        case s.HistoryEquals(actions) if result.passed:
            return f"Edit history matches ({len(actions)} entries)."
        case check:
            actual = _value(result.actual)
            if result.passed:
                return f"{_label(check)}: {actual}"
            return f"{_label(check)}: expected {_value(result.expected)}, found {actual}."


def _describe_balance(result: CheckResult, member: v.Member, amount: Money) -> str:
    expected = f"{member.name} {_position(amount)}"
    if result.passed:
        return expected
    match result.actual:
        case Money() as actual:
            message = f"Expected '{expected}', observed '{member.name} {_position(actual)}'."
        case other:
            return f"Expected '{expected}', observed '{_value(other)}'."
    state = result.before
    if len(state.expenses) != 1 or state.payments:
        return message
    expense_id, expense = next(iter(state.expenses.items()))
    if member not in expense.shares and member not in expense.paid_by:
        return message
    zero = Money(cents=0)
    share = _money(expense.shares.get(member, zero))
    paid = _money(expense.paid_by.get(member, zero))
    return f"{message} {expense_id}: {member.name}'s share {share}, paid {paid}."


def _describe_settlement(result: CheckResult) -> str:
    if result.passed:
        return "Everyone is settled."
    balances = result.before.balances
    return "Expected everyone to be settled. " + ", ".join(
        f"{m.name} {_position(balances[m])}"
        for m in sorted(balances, key=lambda m: m.id)
        if balances[m].cents
    )


def render_failure(result: RunResult) -> str:
    """Render a failed run as a text trace, using only its recorded results.

    Steps appear in execution order, including fixture setup and the final failed
    step. Each line identifies the selected group and step. Failed comparisons show
    the expected and observed values. A passing RunResult raises ValueError.
    """
    if result.passed:
        raise ValueError("A failure trace requires a failed run.")
    lines = [f"{result.story_id} · {result.title}"]
    for item in result.steps:
        loc = item.location
        group = loc.group_key if loc.group_key is not None else item.before.name
        origin = f"fixture {loc.story_id}, " if loc.phase == "fixture" else ""
        marker = "✓" if item.passed else "✗"
        lines.append(f"{marker} [{group}] {origin}step {loc.number} · {_describe(item)}")
    return "\n".join(lines)
