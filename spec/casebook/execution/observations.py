"""Read expected and actual values for a check at a single snapshot."""

from typing import assert_never, overload

from ..declaration import expectations as s
from ..declaration.amounts import Money, cents
from ..results import Comparison, Missing, Recording, Snapshot
from .tabacus import Ledger


@overload
def _payment_value(state: Snapshot, check: s.PaymentCountEquals) -> int | Missing: ...


@overload
def _payment_value(state: Snapshot, check: s.PaymentTotalEquals) -> Money | Missing: ...


def _payment_value(
    state: Snapshot, check: s.PaymentCountEquals | s.PaymentTotalEquals
) -> int | Money | Missing:
    """Count or total accepted payments after the boundary in recording order.

    An unknown member or boundary payment yields Missing. A valid filter
    with no matches gives zero in the requested unit.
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

    matches = (
        entry
        for _, entry in payments
        if (check.sender is None or entry.sender == check.sender)
        and (check.recipient is None or entry.recipient == check.recipient)
    )
    if isinstance(check, s.PaymentCountEquals):
        return sum(1 for _ in matches)
    return cents(sum(entry.amount.cents for entry in matches))


def observe(ledger: Ledger, check: s.Check) -> Comparison:
    """Read a value check against the ledger's current snapshot and return both sides of
    the comparison.

    A missing subject appears as Missing in the actual value. Expected edits are
    normalized before comparison. Reading the check preserves
    the ledger.
    """
    state = ledger.snapshot
    match check:
        case s.BalanceEquals(member, amount):
            return Comparison(amount, state.balances.get(member, Missing(member.name)))
        case s.BalancesEqual(amounts):
            return Comparison(amounts, state.balances)
        case s.EveryoneSettled():
            return Comparison(frozendict.fromkeys(state.balances, cents(0)), state.balances)
        case s.HistoryEquals(actions):
            return Comparison(tuple(ledger.canonical_edit(a) for a in actions), state.history)
        case s.EditCountEquals(count):
            return Comparison(count, len(state.history))
        case s.SuggestionsEqual(transfers):
            return Comparison(transfers, state.suggestions)
        case s.SharesEqual(expense, amounts):
            facts = state.expenses.get(expense.id)
            return Comparison(amounts, Missing(expense.id) if facts is None else facts.shares)
        case s.ContributionsEqual(expense, amounts):
            facts = state.expenses.get(expense.id)
            return Comparison(amounts, Missing(expense.id) if facts is None else facts.paid_by)
        case s.UsesDefinition(expense, definition):
            facts = state.expenses.get(expense.id)
            return Comparison(
                definition, Missing(expense.id) if facts is None else facts.definition
            )
        case s.PaymentCountEquals(count):
            return Comparison(count, _payment_value(state, check))
        case s.PaymentTotalEquals(amount):
            return Comparison(amount, _payment_value(state, check))
        case s.PaymentAmount(payment, amount):
            entry = state.payments.get(payment.id)
            return Comparison(amount, Missing(payment.id) if entry is None else entry.amount)
        case s.PaymentDate(payment, day):
            entry = state.payments.get(payment.id)
            return Comparison(
                day,
                Missing(payment.id) if entry is None else entry.day,
            )
        case s.PaymentRecorder(payment, member, at) if at is not None:
            entry = state.payments.get(payment.id)
            return Comparison(
                Recording(member, at),
                Missing(payment.id) if entry is None else entry.recording,
            )
        case s.PaymentRecorder(payment, member):
            entry = state.payments.get(payment.id)
            return Comparison(
                member, Missing(payment.id) if entry is None else entry.recording.member
            )
        case _:
            assert_never(check)
