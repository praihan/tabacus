"""Format recorded Casebook evidence as human-readable text.

Resolve member names within the Circle being inspected. Show monetary
amounts in dollars and express signed balances from the member's
perspective.

    Recorded balance      Description
    -2500 cents           Jo owes $25.00
        0 cents           Jo is settled
     2500 cents           Jo can collect $25.00

Reports use the recorded snapshots, observations and verdicts.
Formatting a report leaves the execution unchanged.
"""

from collections import Counter
from collections.abc import Mapping
from typing import assert_never

from tabacus_rules.dates import CalendarDate, Instant
from tabacus_rules.payments import PaymentKind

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
    """Resolve display names against one Circle's recorded membership.

    Members with the same name receive an ID suffix, such as Alex (ID 2).
    References to known IDs use the Circle's own names. Unknown IDs
    retain their declared names so rejected attempts remain intelligible.
    """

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


def _contribution_text(contributions: v.Contributions, name: Names) -> str:
    if isinstance(contributions, v.Member):
        return f"paid by {name(contributions)}"
    return f"contributions {_amounts(contributions, name)}"


def _entry_label(entry: v.ExpenseRef | v.Payment | v.DatedDefinition) -> str:
    match entry:
        case v.ExpenseRef():
            return f"expense {entry.id}"
        case v.Payment():
            return f"payment {entry.id}"
        case v.DatedDefinition():
            return f"definition {entry.split_id}/{entry.id}"


def _action(edit: actions.RecordedAction, name: Names, *, attempted: bool = False) -> str:
    action = edit.action
    recorder, at = name(edit.recorder), _value(edit.at, name)
    recording = f"recorder {recorder}, {at}"
    match action:
        case actions.Pay():
            sender, recipient = name(action.sender), name(action.recipient)
            match action.kind:
                case PaymentKind.ORDINARY:
                    payment = f"{sender} to {recipient}, {_money(action.amount)}"
                case PaymentKind.FORGIVENESS:
                    payment = f"{recipient} forgave {_money(action.amount)} of {sender}’s debt"
                    if attempted:
                        payment = f"{recorder} tried to record that {payment}"
                        recording = at
                case _:
                    assert_never(action.kind)
            detail = f"{action.id}: {payment} on {_value(action.on, name)}"
            if action.note is not None:
                detail += f" · Payment note: {action.note!r}"
        case actions.CorrectPayment():
            changes = []
            if action.amount is not None:
                changes.append(f"applied amount to {_money(action.amount)}")
            if action.sender is not None:
                changes.append(f"sender to {name(action.sender)}")
            if action.recipient is not None:
                changes.append(f"recipient to {name(action.recipient)}")
            if action.on is not None:
                changes.append(f"date to {_value(action.on, name)}")
            if action.kind is not None:
                changes.append(f"kind to {_value(action.kind, name)}")
            if action.note is not actions.KEEP_NOTE:
                changes.append("clear note" if action.note is None else f"note to {action.note!r}")
            detail = f"payment {action.payment.id}: correct " + (
                ", ".join(changes) or "(no fields)"
            )
        case actions.Delete(entry):
            detail = f"delete {_entry_label(entry)}"
        case actions.Charge():
            detail = (
                f"{action.expense.id}: cost {_money(action.amount)} on {_value(action.on, name)}, "
                f"{_contribution_text(action.contributions, name)}, split {_value(action.split, name)}"
            )
        case actions.CorrectExpense():
            changes = []
            if action.on is not None:
                changes.append(f"date {_value(action.on, name)}")
            if action.amount is not None:
                changes.append(f"final cost {_money(action.amount)}")
            if action.contributions is not None:
                changes.append(_contribution_text(action.contributions, name))
            if action.split is not None:
                changes.append(f"split {_value(action.split, name)}")
            detail = f"{action.expense.id}: correct expense, " + (
                ", ".join(changes) or "(no fields)"
            )
        case actions.DefineTerms():
            detail = (
                f"{action.definition.split_id}: define {action.definition.id} "
                f"from {_value(action.on, name)}, weights {_value(action.weights, name)}"
            )
        case actions.CorrectTerms():
            changes = []
            if action.on is not None:
                changes.append(f"effective date to {_value(action.on, name)}")
            if action.weights is not None:
                changes.append(f"weights to {_value(action.weights, name)}")
            detail = f"{_value(action.definition, name)}: correct " + (
                ", ".join(changes) or "(no fields)"
            )
        case _:
            assert_never(action)
    return f"{detail} ({recording})"


def _value(value: object, name: Names) -> str:
    match value:
        case CalendarDate():
            return value.value.isoformat()
        case Instant():
            return value.value.isoformat().replace("+00:00", "Z")
        case Money():
            return _money(value)
        case PaymentKind():
            return value.name.lower()
        case str():
            return repr(value)
        case v.NamedSplit():
            return value.id
        case v.ExactShares():
            return f"by exact amount ({_amounts(value.amounts, name) or 'none'})"
        case v.DatedDefinition():
            return f"{value.split_id}/{value.id}"
        case v.Member():
            return name(value)
        case Recording():
            return f"{name(value.member)} at {_value(value.at, name)}"
        case None:
            return "No note"
        case Missing():
            return f"missing {value.subject!r}"
        case v.SuggestedPayment():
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
    if step.recorded_after is not None:
        label += f" recorded after {step.recorded_after.id!r}"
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
        case s.Deleted(entry):
            return f"{_entry_label(entry)} deleted"
        case s.ExpenseDate(expense, _):
            return f"{expense.id} expense date"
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
            return f"{payment.id} applied amount"
        case s.PaymentKindEquals(payment, _):
            return f"{payment.id} payment kind"
        case s.PaymentNote(payment, _):
            return f"{payment.id} payment note"
        case s.PaymentDate(payment, _):
            return f"{payment.id} payment date"
        case s.PaymentRecorder(payment, _) | s.PaymentRecording(payment, _, _):
            return f"{payment.id} original recorder"
        case _:
            assert_never(step)


def failure_details(result: StepResult) -> tuple[str, str, str]:
    """Return (subject, expected, observed) for one failed step.

    Failed checks compare recorded values. Failed attempts compare
    the expected and observed acceptance or rejection.

    An unexpectedly accepted rejection trial is identified as
    uncommitted. A passing step raises ValueError.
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
        if isinstance(check, s.UsesDefinition) and value is None:
            return "One-off split"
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
            detail = _action(attempt, name, attempted=True)
            return f"{detail} — expected rejection ({because}), accepted"
        case s.Rejects(attempt, because), Rejected(reason):
            detail = _action(attempt, name, attempted=True)
            if result.passed:
                return f"{detail} — rejected as expected. {reason}"
            return f"{detail} — expected rejection ({because}), observed rejection ({reason})"
        case actions.RecordedAction(), Accepted(edit):
            return _action(edit, name)
        case actions.RecordedAction() as step, Rejected(reason):
            return f"{_action(step, name, attempted=True)} — rejected. {reason}"
        case _:
            assert_never(outcome)


def _describe_check(result: CheckResult, name: Names) -> str:
    match result.step:
        case s.BalanceEquals(member, amount):
            return _describe_balance(result, member, amount, name)
        case s.EveryoneSettled():
            return _describe_settlement(result, name)
        case s.HistoryEquals(()) if result.passed:
            return "The edit history is empty."
        case s.HistoryEquals(edits) if result.passed:
            noun = "edit" if len(edits) == 1 else "edits"
            return f"Edit history matches ({len(edits)} {noun})."
        case s.SuggestionsEqual(()) if result.passed:
            return "No payments suggested."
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
    # A single expense can explain the entire balance before any payments.
    if len(state.expenses) != 1 or state.payments:
        return message
    expense_id, expense = next(iter(state.expenses.items()))
    if member not in expense.shares and member not in expense.contributions:
        return message
    zero = Money(cents=0)
    share = _money(expense.shares.get(member, zero))
    contribution = _money(expense.contributions.get(member, zero))
    return f"{message} {expense_id}: {name(member)}'s share {share}, contribution {contribution}."


def _open_balances(state: Snapshot, name: Names) -> str:
    return ", ".join(
        f"{name(m)} {_position(state.balances[m])}"
        for m in sorted(state.balances, key=lambda m: m.id)
        if state.balances[m].cents
    )


def _describe_settlement(result: CheckResult, name: Names) -> str:
    if result.passed:
        return "Everyone is settled."
    return "Expected everyone to be settled. " + _open_balances(result.before, name)


def _location(result: RunResult, step: StepResult) -> str:
    loc = step.location
    group = loc.group_key if loc.group_key is not None else result.initial[None].name
    origin = f"fixture {loc.story_id}, " if loc.phase == "fixture" else ""
    return f"[{group}] {origin}step {loc.number}"


def render_summary(result: RunResult) -> str:
    """Show the verdict, marked focus and final state of every Circle.

    When the run reaches a focus, compare the member's balance and
    suggested payments immediately before and after the attempt.

    Each Circle's ending includes open balances, the recorded payment
    count and the gross total of applied amounts, including setup.
    """
    verdict = "Passed" if result.passed else f"Failed at {_location(result, result.steps[-1])}"
    lines = [f"{result.story_id} · {verdict}"]
    focus = result.focus
    if focus is None:
        lines.append("No marked attempt reached.")
    else:
        member = focus.focus_member
        assert member is not None
        name = Names(focus.before)
        lines.append(f"Focus {_location(result, focus)} · {_describe_attempt(focus, name)}")
        for label, state in (("Before", focus.before), ("After", focus.after)):
            lines.append(
                f"  {label} · {name(member)} {_position(state.balances[member])} · "
                f"Suggested payments: {_value(state.suggestions_for(member), name)}"
            )

    for key, state in result.final.items():
        group = state.name if key is None else f"{state.name} [{key}]"
        payments = state.payments
        total = Money(cents=sum(p.amount.cents for p in payments.values()))
        noun = "payment" if len(payments) == 1 else "payments"
        ending = _open_balances(state, Names(state)) or "Everyone is settled."
        lines.append(
            f"Final {group} · {len(payments)} recorded {noun} totaling {_money(total)} · {ending}"
        )
    return "\n".join(lines)


def render_trace(result: RunResult) -> str:
    """Show every executed attempt and check, including fixture setup.

    Each step identifies its Circle, step number and verdict. Numbering
    restarts for each fixture or scenario. A failed trace ends at the
    first discrepancy.
    """
    lines = [f"{result.story_id} · {result.title}"]
    names = {key: Names(state) for key, state in result.initial.items()}
    for item in result.steps:
        marker = "✓" if item.passed else "✗"
        detail = _describe(item, names[item.location.group_key])
        lines.append(f"{marker} {_location(result, item)} · {detail}")
    return "\n".join(lines)


def render_failure(result: RunResult) -> str:
    """Render the recorded trace through the failed step. Raise ValueError for a passing run."""
    if result.passed:
        raise ValueError("A failure trace requires a failed run.")
    return render_trace(result)
