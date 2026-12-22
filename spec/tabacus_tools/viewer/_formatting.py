"""Format recorded facts consistently throughout the walkthrough.

Amounts and weights use integer arithmetic. Displayed percentages
are rounded independently and may not sum to 100%. Calendar dates
retain their stated day, while recording times are shown in UTC.
"""

from datetime import date
from typing import assert_never

from casebook import (
    AmountsByMember,
    CalendarDate,
    DatedDefinition,
    ExactShares,
    ExpenseRef,
    Instant,
    Member,
    NamedSplit,
    Payment,
    PaymentKind,
    RecordedAction,
    ShareWeights,
)
from casebook.declaration.actions import (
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

from ._timeline import Stop

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def money(cents: int, *, fixed: bool = False) -> str:
    """Format integer cents as dollars.

    >>> money(2500), money(2500, fixed=True), money(-1)
    ('$25', '$25.00', '-$0.01')
    """
    dollars, remainder = divmod(abs(cents), 100)
    fraction = f".{remainder:02}" if fixed or remainder else ""
    return f"{'-' if cents < 0 else ''}${dollars:,}{fraction}"


def balance_label(cents: int) -> str:
    """Label a signed balance as Owes, Settled or Collects."""
    if not cents:
        return "Settled"
    return ("Owes " if cents < 0 else "Collects ") + money(abs(cents))


def percentage(weight: int, total: int) -> str:
    """Format a nonnegative weight's share of a positive total to the nearest 0.1%."""
    whole, tenth = divmod((weight * 1000 + total // 2) // total, 10)
    return f"{whole}.{tenth}%" if tenth else f"{whole}%"


def amount_for(amounts: AmountsByMember, member: Member) -> str:
    """Distinguish an absent allocation (—) from a recorded zero ($0)."""
    return money(amounts[member].cents) if member in amounts else "—"


def _date(value: date) -> str:
    return f"{_MONTHS[value.month - 1]} {value.day}, {value.year}"


def day_label(day: CalendarDate | Instant) -> str:
    """Show the stated calendar day or the UTC day of a recording instant."""
    return _date(day.value)


def recorded_at(instant: Instant) -> str:
    """Show the recording time in UTC, preserving sub-minute precision."""
    stamp = instant.value
    time = stamp.time()
    precision = "auto" if time.second or time.microsecond else "minutes"
    return f"{_date(stamp)} · {time.isoformat(timespec=precision)} UTC"


def payment_label(payment: Pay | PaymentFacts, name: Names) -> str:
    """Lead with the sender for an ordinary payment or the member forgiving the debt."""
    match payment.kind:
        case PaymentKind.ORDINARY:
            return f"{name(payment.sender)} paid {name(payment.recipient)}"
        case PaymentKind.FORGIVENESS:
            return f"{name(payment.recipient)} forgave {name(payment.sender)}"
        case _:
            assert_never(payment.kind)


def payment_day(kind: PaymentKind, day: CalendarDate) -> str:
    """Label the payment date independently of when the entry was recorded."""
    match kind:
        case PaymentKind.ORDINARY:
            return f"Paid {day_label(day)}"
        case PaymentKind.FORGIVENESS:
            return f"Forgiven {day_label(day)}"
        case _:
            assert_never(kind)


def event_title(stop: Stop, name: Names) -> str:
    """Describe the event as recorded, using the snapshots on either side of a correction.

    Committed payments name the sender and recipient. Uncommitted
    attempts name the recorder and describe the proposed edit.
    """
    if not stop.attempt:
        return "Starting balances"
    edit = stop.attempt.edit
    action, recorder = edit.action, name(edit.recorder)
    if not stop.attempt.committed:
        return f"{recorder} tried to " + _proposal(edit, name)

    match action:
        case Pay():
            return f"{payment_label(action, name)} {money(action.amount.cents)}"
        case CorrectPayment():
            label = record_label(action.payment.id)
            amount = f" to {money(action.amount.cents)}" if action.amount is not None else ""
            return f"{recorder} corrected payment {label}{amount}"
        case Delete():
            return f"{recorder} deleted {deletion_label(action)}"
        case Charge():
            label = record_label(action.expense.id)
            cost = money(action.amount.cents)
            if isinstance(action.contributions, Member):
                return f"{name(action.contributions)} paid {cost} for {label}"
            # A contributor may have received money. The total alone cannot tell us who paid.
            return f"{recorder} recorded {label} for {cost}"
        case CorrectExpense():
            label = record_label(action.expense.id)
            previous = stop.before.expenses[action.expense.id]
            if action.on is not None and action.on != previous.day:
                return f"{recorder} moved {label} from {day_label(previous.day)} to {day_label(action.on)}"
            if action.amount is not None and action.amount != previous.cost:
                return f"{recorder} corrected {label} to {money(action.amount.cents)}"
            if action.contributions is not None and action.split is None:
                return f"{recorder} corrected the contributions for {label}"
            if action.split is not None and action.contributions is None:
                return f"{recorder} corrected the split for {label}"
            return f"{recorder} corrected {label}"
        case DefineTerms() | CorrectTerms():
            definition = action.definition
            terms = next(d for d in stop.state.definitions if d.definition == definition)
            label = f"{record_label(definition.split_id)} split from {day_label(terms.on)}"
            if isinstance(action, DefineTerms):
                return f"{recorder} set the {label}"
            if action.on is not None:
                previous = next(d for d in stop.before.definitions if d.definition == definition)
                if previous.on != terms.on:
                    return f"{recorder} moved the {record_label(definition.split_id)} split from {day_label(previous.on)} to {day_label(terms.on)}"
            weights = terms.weights.values()
            equal = len(weights) > 1 and len(set(weights)) == 1
            return f"{recorder} corrected the {label}" + (" to equal shares" if equal else "")
        case _:
            assert_never(action)


def record_label(key: str) -> str:
    """Format an ID for display. Keep the original key for lookups since labels can coincide."""
    text = str(key).replace("-", " ").replace("_", " ")
    return text[:1].upper() + text[1:]


def deletion_label(action: Delete) -> str:
    """Identify the type as well as the entry, since different kinds can share an ID."""
    match action.entry:
        case ExpenseRef() as bill:
            return f"expense {record_label(bill.id)}"
        case Payment() as payment:
            return f"payment {record_label(payment.id)}"
        case DatedDefinition() as terms:
            return f"the {record_label(terms.split_id)} split ({terms.id})"
        case _:
            assert_never(action.entry)


def _proposal(edit: RecordedAction, name: Names) -> str:
    match edit.action:
        case Pay(kind=PaymentKind.FORGIVENESS, sender=debtor, recipient=creditor, amount=amount):
            return (
                f"record {name(creditor)} forgiving {money(amount.cents)} of {name(debtor)}’s debt"
            )
        case Pay(sender=sender, recipient=recipient, amount=amount):
            return f"record {money(amount.cents)} from {name(sender)} to {name(recipient)}"
        case CorrectPayment(payment=payment):
            return f"correct payment {record_label(payment.id)}"
        case Delete() as deletion:
            return f"delete {deletion_label(deletion)}"
        case CorrectExpense(expense=bill, on=day) if day is not None:
            return f"move {record_label(bill.id)} to {day_label(day)}"
        case Charge(expense=bill, amount=amount) | CorrectExpense(expense=bill, amount=amount):
            if amount is None:
                return f"record a correction to {record_label(bill.id)}"
            return f"record {money(amount.cents)} for {record_label(bill.id)}"
        case CorrectTerms(definition=terms, on=day) if day is not None:
            return f"move the {record_label(terms.split_id)} split ({terms.id}) to {day_label(day)}"
        case DefineTerms(definition=terms) | CorrectTerms(definition=terms):
            return f"record the {record_label(terms.split_id)} split ({terms.id})"
        case _:
            assert_never(edit.action)


def unchanged_reason(attempt: AttemptResult) -> str:
    """Give the rejection reason or explain why Casebook discarded an accepted trial."""
    if isinstance(attempt.observation, Rejected):
        return str(attempt.observation.reason)
    return "Casebook expected a rejection. The accepted trial was never committed."


def _amounts(amounts: AmountsByMember, name: Names) -> str:
    return ", ".join(f"{name(m)} {money(a.cents)}" for m, a in amounts.items()) or "None"


def contribution_label(contributions: Member | AmountsByMember, name: Names) -> str:
    """Show each signed amount when individual contributions were specified."""
    if isinstance(contributions, Member):
        return name(contributions)
    return _amounts(contributions, name)


def split_label(
    split: NamedSplit | DatedDefinition | ShareWeights | ExactShares, name: Names
) -> str:
    """Show the split name, dated definition or one-off terms in recorded order."""
    match split:
        case NamedSplit():
            return record_label(split.id)
        case DatedDefinition():
            return f"{record_label(split.split_id)} · {split.id}"
        case ExactShares():
            return f"By exact amount · {_amounts(split.amounts, name)}"
        case frozendict():
            return " · ".join(f"{name(m)} × {w}" for m, w in split.items()) or "None"
        case _:
            assert_never(split)
