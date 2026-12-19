"""Format recorded values without converting identifiers or cents to floating point."""

from collections import Counter
from datetime import date
from typing import assert_never

from casebook import (
    AmountsByMember,
    CalendarDate,
    DatedDefinition,
    Instant,
    Member,
    NamedSplit,
    RecordedAction,
    ShareWeights,
)
from casebook.declaration.actions import Charge, CorrectCharge, CorrectTerms, DefineTerms, Pay
from casebook.results import Accepted, AttemptResult, Rejected, Snapshot

from ._timeline import Stop

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def money(cents: int, *, fixed: bool = False) -> str:
    """Show whole dollars compactly unless the amount includes cents or needs two places."""
    dollars, remainder = divmod(abs(cents), 100)
    fraction = f".{remainder:02}" if fixed or remainder else ""
    return f"{'-' if cents < 0 else ''}${dollars:,}{fraction}"


def balance_label(cents: int) -> str:
    """Describe a signed balance without losing the direction of the obligation."""
    if not cents:
        return "Settled"
    return ("Owes " if cents < 0 else "Collects ") + money(abs(cents))


def percentage(weight: int, total: int) -> str:
    """Round a nonnegative fraction to the nearest tenth of a percent for display."""
    whole, tenth = divmod((weight * 1000 + total // 2) // total, 10)
    return f"{whole}.{tenth}%" if tenth else f"{whole}%"


def amount_for(amounts: AmountsByMember, member: Member) -> str:
    """Distinguish an absent payer or share from a recorded zero."""
    return money(amounts[member].cents) if member in amounts else "—"


def _date(value: date) -> str:
    return f"{_MONTHS[value.month - 1]} {value.day}, {value.year}"


def day_label(day: CalendarDate | Instant) -> str:
    """A calendar date stays the same wherever the viewer is opened."""
    return _date(day.value)


def recorded_at(instant: Instant) -> str:
    """Casebook normalizes recording times to UTC. Retain sub-minute precision."""
    stamp = instant.value
    time = stamp.time()
    precision = "auto" if time.second or time.microsecond else "minutes"
    return f"{_date(stamp)} · {time.isoformat(timespec=precision)} UTC"


class Names:
    """Use Circle-local names, identifying duplicates and retaining declared outsiders."""

    def __init__(self, state: Snapshot) -> None:
        counts = Counter(m.name for m in state.balances)
        self._labels = {
            m: f"{m.name} (ID {m.id})" if counts[m.name] > 1 else m.name for m in state.balances
        }

    def __call__(self, member: Member) -> str:
        return str(self._labels.get(member, member.name))


def recorded_action(attempt: AttemptResult) -> RecordedAction:
    """Prefer the normalized observation, including for an uncommitted trial."""
    if isinstance(attempt.observation, Accepted):
        return attempt.observation.edit
    step = attempt.step
    return step if isinstance(step, RecordedAction) else step.attempt


def event_title(stop: Stop, name: Names) -> str:
    """Describe the recorded action and distinguish an attempt from a committed edit."""
    if not stop.attempt:
        return "Starting balances"
    edit = recorded_action(stop.attempt)
    action, recorder = edit.action, name(edit.recorder)
    committed = stop.before is not stop.state
    if not committed:
        return f"{recorder} tried to record " + _proposal(edit, name)

    match action:
        case Pay():
            return (
                f"{name(action.sender)} paid {name(action.recipient)} {money(action.amount.cents)}"
            )
        case Charge():
            paid = action.paid_by
            payer = name(paid) if isinstance(paid, Member) else " and ".join(map(name, paid))
            return (
                f"{payer} paid {money(action.amount.cents)} for {record_label(action.expense.id)}"
            )
        case CorrectCharge():
            return f"{recorder} corrected {record_label(action.expense.id)} to {money(action.amount.cents)}"
        case DefineTerms() | CorrectTerms():
            definition = action.definition
            terms = next(d for d in stop.state.definitions if d.definition == definition)
            label = f"{record_label(definition.split_id)} split from {day_label(terms.on)}"
            if isinstance(action, DefineTerms):
                return f"{recorder} set the {label}"
            weights = action.weights.values()
            equal = len(weights) > 1 and len(set(weights)) == 1
            return f"{recorder} corrected the {label}" + (" to equal shares" if equal else "")
        case _:
            assert_never(action)


def record_label(key: str) -> str:
    """Use the same readable expense and agreement names in history and the ledger."""
    text = str(key).replace("-", " ").replace("_", " ")
    return text[:1].upper() + text[1:]


def _proposal(edit: RecordedAction, name: Names) -> str:
    match edit.action:
        case Pay(sender=sender, recipient=recipient, amount=amount):
            return f"{money(amount.cents)} from {name(sender)} to {name(recipient)}"
        case Charge(expense=bill, amount=amount) | CorrectCharge(expense=bill, amount=amount):
            return f"{money(amount.cents)} for {record_label(bill.id)}"
        case DefineTerms(definition=terms) | CorrectTerms(definition=terms):
            return f"the {record_label(terms.split_id)} split ({terms.id})"
        case _:
            assert_never(edit.action)


def unchanged_reason(attempt: AttemptResult) -> str:
    """Explain an uncommitted edit, including a trial that unexpectedly succeeded."""
    if isinstance(attempt.observation, Rejected):
        return str(attempt.observation.reason)
    return "Casebook expected a rejection. The accepted trial was never committed."


def payer_label(paid: Member | AmountsByMember, name: Names) -> str:
    """Include the individual amounts when contributions were specified."""
    if isinstance(paid, Member):
        return name(paid)
    return ", ".join(f"{name(m)} {money(a.cents)}" for m, a in paid.items()) or "None"


def split_label(split: NamedSplit | DatedDefinition | ShareWeights, name: Names) -> str:
    """Describe a named agreement, an exact definition or the supplied raw weights."""
    match split:
        case NamedSplit():
            return record_label(split.id)
        case DatedDefinition():
            return f"{record_label(split.split_id)} · {split.id}"
        case _:
            return " · ".join(f"{name(m)} × {w}" for m, w in split.items()) or "None"
