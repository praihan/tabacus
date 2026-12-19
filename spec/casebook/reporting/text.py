"""Text traces and individual failure details from recorded Casebook results."""

from collections import Counter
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
    Snapshot,
    StepResult,
    UnrecordableEdit,
)


class Names:
    """Use Circle-local names, identifying duplicates and retaining declared outsiders."""

    def __init__(self, state: Snapshot) -> None:
        counts = Counter(m.name for m in state.balances)
        self._labels = {
            m: f"{m.name} (ID {m.id})" if counts[m.name] > 1 else m.name for m in state.balances
        }

    def __call__(self, member: v.Member) -> str:
        return str(self._labels.get(member, member.name))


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


def _amounts(values: Mapping[v.Member, Money], name: Names) -> str:
    return ", ".join(f"{name(m)} {_money(values[m])}" for m in sorted(values, key=lambda m: m.id))


def _payer_text(payers: v.Payers, name: Names) -> str:
    return name(payers) if isinstance(payers, v.Member) else _amounts(payers, name)


def _action(edit: actions.RecordedAction, name: Names) -> str:
    action = edit.action
    match action:
        case actions.Pay():
            detail = (
                f"{action.id}: {name(action.sender)} to {name(action.recipient)}, "
                f"{_money(action.amount)} on {_value(action.on, name)}"
            )
        case actions.Charge():
            detail = (
                f"{action.expense.id}: charge {_money(action.amount)} on {_value(action.on, name)}, "
                f"paid by {_payer_text(action.paid_by, name)}, split {_value(action.split, name)}"
            )
        case actions.CorrectCharge():
            detail = f"{action.expense.id}: correct charge to {_money(action.amount)}"
            if action.paid_by is not None:
                detail += f", paid by {_payer_text(action.paid_by, name)}"
        case actions.DefineTerms():
            detail = (
                f"{action.definition.split_id}: define {action.definition.id} "
                f"from {_value(action.on, name)}, weights {_value(action.weights, name)}"
            )
        case actions.CorrectTerms():
            detail = f"{_value(action.definition, name)}: correct weights to {_value(action.weights, name)}"
        case _:
            assert_never(action)
    return f"{detail} (recorder {name(edit.recorder)}, {_value(edit.at, name)})"


def _value(value: object, name: Names) -> str:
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
            return name(value)
        case Recording():
            return f"{name(value.member)} at {_value(value.at, name)}"
        case None:
            return "One-off split"
        case Missing():
            return f"missing {value.subject!r}"
        case v.Transfer():
            return f"{name(value.sender)} to {name(value.recipient)} {_money(value.amount)}"
        case UnrecordableEdit():
            return f"{_action(value.edit, name)} (invalid edit: {value.reason})"
        case actions.RecordedAction():
            return _action(value, name)
        case tuple():
            return ", ".join(_value(item, name) for item in value) or "(none)"
        case Mapping():
            return (
                ", ".join(f"{_value(k, name)} {_value(vv, name)}" for k, vv in value.items())
                or "(none)"
            )
        case _:
            return str(value)


def _payment_label(
    label: str, step: s.PaymentCountEquals | s.PaymentTotalEquals, name: Names
) -> str:
    if step.sender is not None:
        label += f" from {name(step.sender)}"
    if step.recipient is not None:
        label += f" to {name(step.recipient)}"
    if step.after is not None:
        label += f" after {step.after.id!r}"
    return label


def _label(step: s.Check, name: Names) -> str:
    match step:
        case s.BalanceEquals(member, _):
            return f"{name(member)}'s balance"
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
            return _payment_label("Payment count", step, name)
        case s.PaymentTotalEquals():
            return _payment_label("Gross payment total", step, name)
        case s.PaymentAmount(payment, _):
            return f"{payment.id} amount"
        case s.PaymentDate(payment, _):
            return f"{payment.id} payment date"
        case s.PaymentRecorder(payment, _) | s.PaymentRecording(payment, _, _):
            return f"{payment.id} recorder"
        case _:
            assert_never(step)


def failure_details(result: StepResult) -> tuple[str, str, str]:
    """Return the subject, expected outcome and observation of a single failed step.

    Preserve the recorded order and local member identities. Rejection trials
    never commit an edit, even when unexpectedly accepted. Reject passing steps.
    """
    if result.passed:
        raise ValueError("Failure details require a failed step.")
    if isinstance(result, AttemptResult):
        expected = (
            f"Rejection · {result.step.because}"
            if isinstance(result.step, s.Rejects)
            else "Acceptance"
        )
        observed = (
            "Accepted during the trial. No edit was committed."
            if isinstance(result.observation, Accepted)
            else f"Rejection · {result.observation.reason}"
        )
        return "Attempted edit", expected, observed

    name = Names(result.before)
    check, wanted, actual = result.checked

    def describe(value: object) -> str:
        if isinstance(check, s.BalanceEquals) and isinstance(value, Money):
            return "Settled" if not value.cents else _position(value).capitalize()
        if isinstance(check, (s.BalancesEqual, s.EveryoneSettled)) and isinstance(value, Mapping):
            return ", ".join(f"{name(m)} {_position(v)}" for m, v in value.items()) or "(none)"
        return _value(value, name)

    return _label(check, name), describe(wanted), describe(actual)


def _describe(result: StepResult, name: Names) -> str:
    match result:
        case AttemptResult():
            return _describe_attempt(result, name)
        case CheckResult():
            return _describe_check(result, name)
        case _:
            assert_never(result)


def _describe_attempt(result: AttemptResult, name: Names) -> str:
    outcome = result.step, result.observation
    match outcome:
        case s.Rejects(attempt, because), Accepted():
            return f"{_action(attempt, name)} — expected rejection ({because}), accepted"
        case s.Rejects(attempt, because), Rejected(reason):
            if result.passed:
                return f"{_action(attempt, name)} — rejected as expected. {reason}"
            return (
                f"{_action(attempt, name)} — expected rejection ({because}), "
                f"observed rejection ({reason})"
            )
        case actions.RecordedAction(), Accepted(edit):
            return _action(edit, name)
        case actions.RecordedAction() as step, Rejected(reason):
            return f"{_action(step, name)} — rejected. {reason}"
        case _:
            assert_never(outcome)


def _describe_check(result: CheckResult, name: Names) -> str:
    match result.step:
        case s.BalanceEquals(member, amount):
            return _describe_balance(result, member, amount, name)
        case s.EveryoneSettled():
            return _describe_settlement(result, name)
        case s.HistoryEquals(actions) if result.passed:
            return f"Edit history matches ({len(actions)} entries)."
        case check if result.passed:
            return f"{_label(check, name)}: {_value(result.actual, name)}"
        case _:
            label, expected, observed = failure_details(result)
            return f"{label}: expected {expected}, found {observed}."


def _describe_balance(result: CheckResult, member: v.Member, amount: Money, name: Names) -> str:
    expected = f"{name(member)} {_position(amount)}"
    if result.passed:
        return expected
    actual = result.actual
    if not isinstance(actual, Money):
        return f"Expected '{expected}', observed '{_value(actual, name)}'."
    message = f"Expected '{expected}', observed '{name(member)} {_position(actual)}'."
    state = result.before
    if len(state.expenses) != 1 or state.payments:
        return message
    expense_id, expense = next(iter(state.expenses.items()))
    if member not in expense.shares and member not in expense.paid_by:
        return message
    zero = Money(cents=0)
    share = _money(expense.shares.get(member, zero))
    paid = _money(expense.paid_by.get(member, zero))
    return f"{message} {expense_id}: {name(member)}'s share {share}, paid {paid}."


def _describe_settlement(result: CheckResult, name: Names) -> str:
    if result.passed:
        return "Everyone is settled."
    balances = result.before.balances
    return "Expected everyone to be settled. " + ", ".join(
        f"{name(m)} {_position(balances[m])}"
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
    names = {key: Names(state) for key, state in result.initial.items()}
    for item in result.steps:
        loc = item.location
        group = loc.group_key if loc.group_key is not None else item.before.name
        origin = f"fixture {loc.story_id}, " if loc.phase == "fixture" else ""
        marker = "✓" if item.passed else "✗"
        detail = _describe(item, names[loc.group_key])
        lines.append(f"{marker} [{group}] {origin}step {loc.number} · {detail}")
    return "\n".join(lines)
