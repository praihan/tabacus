"""Read expected and actual values for a check at a single snapshot."""

from collections.abc import Iterator
from typing import Never

from ..declaration import expectations as s
from ..declaration.amounts import Money, cents
from ..results import Checked, Missing, Recording, Snapshot
lazy from .adapter import CircleAdapter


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
    if check.after is not None:
        # Consume the boundary itself even if it would fail the member filters.
        for payment_id, _ in payments:
            if payment_id == check.after.id:
                break
        else:
            return Missing(check.after.id)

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
    """Return the check, its expected value and the value in the current snapshot.

    A missing subject gives an actual value of Missing. Expected edits are
    normalized for comparison. The original check and Circle are unchanged.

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
        case s.SuggestionsEqual(transfers):
            return check, transfers, state.suggestions
        case s.SharesEqual(expense, amounts):
            facts = state.expenses.get(expense.id)
            return check, amounts, Missing(expense.id) if facts is None else facts.shares
        case s.ContributionsEqual(expense, amounts):
            facts = state.expenses.get(expense.id)
            return check, amounts, Missing(expense.id) if facts is None else facts.paid_by
        case s.UsesDefinition(expense, definition):
            facts = state.expenses.get(expense.id)
            return check, definition, Missing(expense.id) if facts is None else facts.definition
        case s.PaymentCountEquals(count):
            match _matching_amounts(state, check):
                case Missing() as missing:
                    return check, count, missing
                case amounts:
                    return check, count, sum(1 for _ in amounts)
        case s.PaymentTotalEquals(amount):
            match _matching_amounts(state, check):
                case Missing() as missing:
                    return check, amount, missing
                case amounts:
                    return check, amount, cents(sum(m.cents for m in amounts))
        case s.PaymentAmount(payment, amount):
            entry = state.payments.get(payment.id)
            return check, amount, Missing(payment.id) if entry is None else entry.amount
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
