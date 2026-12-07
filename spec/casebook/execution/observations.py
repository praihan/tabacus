"""Read expected and actual values for a check at a single snapshot."""

from datetime import date
from typing import assert_never

from ..declaration import steps as s
from ..declaration.amounts import cents
from ..results import Comparison, Missing, Recording
from .tabacus import Ledger, canonical_instant


def observe(ledger: Ledger, check: s.Check) -> Comparison:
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
            bill = state.expenses.get(expense.id)
            return Comparison(amounts, Missing(expense.id) if bill is None else bill.shares)
        case s.UsesDefinition(expense, definition_id):
            bill = state.expenses.get(expense.id)
            return Comparison(
                definition_id, Missing(expense.id) if bill is None else bill.definition_id
            )
        case s.PaymentAmount(payment, amount):
            entry = state.payments.get(payment.id)
            return Comparison(amount, Missing(payment.id) if entry is None else entry.amount)
        case s.PaymentDate(payment, day):
            entry = state.payments.get(payment.id)
            return Comparison(
                date.fromisoformat(day).isoformat(),
                Missing(payment.id) if entry is None else entry.day,
            )
        case s.PaymentRecorder(payment, member, at):
            entry = state.payments.get(payment.id)
            if at is None:
                return Comparison(
                    member, Missing(payment.id) if entry is None else entry.recording.member
                )
            return Comparison(
                Recording(member, canonical_instant(at)),
                Missing(payment.id) if entry is None else entry.recording,
            )
        case _:
            assert_never(check)
