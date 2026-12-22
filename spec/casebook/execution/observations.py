"""Resolve declared checks against a single Circle snapshot.

Each observation preserves the original check alongside its expected
and actual values. CheckResult determines the verdict.

    Actual value       Meaning
    Missing("lunch")   The referenced expense does not exist.
    None               The expense exists and uses a one-off split.
    cents(0)           A recorded or calculated amount is zero.

A missing subject always fails a check. A valid selection containing
no payments has a count and total of zero.
"""

from collections.abc import Iterator
from typing import Never

from ..declaration import expectations as s
from ..declaration.actions import Delete
from ..declaration.amounts import Money, cents
from ..declaration.vocabulary import DatedDefinition, ExpenseRef, Payment
from ..results import Checked, Missing, Recording, Snapshot
from .adapter import CircleAdapter


def _matching_amounts(
    state: Snapshot, check: s.PaymentCountEquals | s.PaymentTotalEquals
) -> Iterator[Money] | Missing:
    """Return matching payment amounts in acceptance order, excluding the boundary.

    An unknown member or boundary payment gives Missing. A valid filter
    with no matches gives an empty iterator.
    """
    for member in (check.sender, check.recipient):
        if member is not None and member not in state.balances:
            return Missing(member.name)

    payments = iter(state.payments.items())
    if check.recorded_after is not None:
        # Consume the boundary itself even if it would fail the member filters.
        for payment_id, _ in payments:
            if payment_id == check.recorded_after.id:
                break
        else:
            return Missing(check.recorded_after.id)

    return (
        entry.amount
        for _, entry in payments
        if (check.sender is None or entry.sender == check.sender)
        and (check.recipient is None or entry.recipient == check.recipient)
    )


def _invalid_check(check: Never) -> Never:
    """Keep dispatch exhaustive for ty and explain misplaced actions in untyped stories."""
    raise TypeError(f"Expected a check, got {type(check).__name__}. Yield actions separately.")


def observe(adapter: CircleAdapter, check: s.Check) -> Checked:
    """Return (check, expected, actual) without changing the Circle.

    Normalize the changes in the expected history through canonical_edit().
    Preserve the original declaration for reporting.

    >>> from casebook import circle, member, payment
    >>> jo = member("Jo", id=1)
    >>> adapter = CircleAdapter.create(circle("Home", members=(jo,)))
    >>> check = payment("rent").was_recorded_by(jo)
    >>> observe(adapter, check) == (check, jo, Missing("rent"))
    True
    """
    state = adapter.snapshot
    match check:
        case s.BalanceEquals(member, amount):
            return check, amount, state.balances.get(member, Missing(member.name))
        case s.BalancesEqual(amounts):
            return check, amounts, state.balances
        case s.EveryoneSettled():
            return check, frozendict.fromkeys(state.balances, cents(0)), state.balances
        case s.HistoryEquals(actions):
            expected = tuple(adapter.canonical_edit(a) for a in actions)
            return check, expected, state.history
        case s.EditCountEquals(count):
            return check, count, len(state.history)
        case s.Deleted(entry):
            match entry:
                case ExpenseRef():
                    current = entry.id in state.expenses
                case Payment():
                    current = entry.id in state.payments
                case DatedDefinition():
                    current = any(d.definition == entry for d in state.definitions)
            if current:
                return check, True, False
            deletion = Delete(entry)
            if not any(edit.action == deletion for edit in state.history):
                return check, True, Missing(entry.id)
            return check, True, True
        case s.SuggestionsEqual(suggestions):
            return check, suggestions, state.suggestions
        case s.ExpenseDate(expense, day):
            facts = state.expenses.get(expense.id)
            return check, day, Missing(expense.id) if facts is None else facts.day
        case s.SharesEqual(expense, amounts):
            facts = state.expenses.get(expense.id)
            return check, amounts, Missing(expense.id) if facts is None else facts.shares
        case s.ContributionsEqual(expense, amounts):
            facts = state.expenses.get(expense.id)
            return check, amounts, Missing(expense.id) if facts is None else facts.contributions
        case s.UsesDefinition(expense, definition):
            facts = state.expenses.get(expense.id)
            return check, definition, Missing(expense.id) if facts is None else facts.definition
        case s.PaymentCountEquals(count):
            matches = _matching_amounts(state, check)
            actual = matches if isinstance(matches, Missing) else sum(1 for _ in matches)
            return check, count, actual
        case s.PaymentTotalEquals(amount):
            matches = _matching_amounts(state, check)
            actual = (
                matches if isinstance(matches, Missing) else cents(sum(m.cents for m in matches))
            )
            return check, amount, actual
        case s.PaymentAmount(payment, amount):
            entry = state.payments.get(payment.id)
            return check, amount, Missing(payment.id) if entry is None else entry.amount
        case s.PaymentKindEquals(payment, kind):
            entry = state.payments.get(payment.id)
            return check, kind, Missing(payment.id) if entry is None else entry.kind
        case s.PaymentNote(payment, note):
            entry = state.payments.get(payment.id)
            return check, note, Missing(payment.id) if entry is None else entry.note
        case s.PaymentDate(payment, day):
            entry = state.payments.get(payment.id)
            return check, day, Missing(payment.id) if entry is None else entry.day
        case s.PaymentRecorder(payment, member):
            entry = state.payments.get(payment.id)
            return check, member, Missing(payment.id) if entry is None else entry.recording.member
        case s.PaymentRecording(payment, member, at):
            entry = state.payments.get(payment.id)
            actual = Missing(payment.id) if entry is None else entry.recording
            return check, Recording(member, at), actual
        case _:
            _invalid_check(check)
