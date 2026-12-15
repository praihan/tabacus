"""Read expected and actual values for a check at a single snapshot."""

from typing import assert_never

from ..declaration import expectations as s
from ..declaration.amounts import cents
from ..results import Comparison, Missing, Recording
from .tabacus import Ledger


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
        case s.PaymentAmount(payment, amount):
            entry = state.payments.get(payment.id)
            return Comparison(amount, Missing(payment.id) if entry is None else entry.amount)
        case s.PaymentDate(payment, day):
            entry = state.payments.get(payment.id)
            return Comparison(
                day,
                Missing(payment.id) if entry is None else entry.day,
            )
        case s.PaymentRecorder(payment, member, at):
            entry = state.payments.get(payment.id)
            if at is None:
                return Comparison(
                    member, Missing(payment.id) if entry is None else entry.recording.member
                )
            return Comparison(
                Recording(member, at),
                Missing(payment.id) if entry is None else entry.recording,
            )
        case _:
            assert_never(check)
