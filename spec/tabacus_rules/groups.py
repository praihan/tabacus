"""A Circle keeps its current records and the history of how they changed.

An expense's date selects its split terms. A payment's date records when the
transfer took place or the agreement took effect. Edits appear in acceptance
order, including when a member records an earlier expense or payment today.

Related design

- [Circle membership](../design/groups.md#membership)
- [Ledger entries](../design/ledger.md#rules-for-ledger-entries)
- [Edits](../design/ledger.md#edits)
- [Edit history](../design/ledger.md#history)
- [Named split recalculation limit](../design/splits.md#recalculation-limit)
"""

from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import assert_never

from ._errors import RuleViolation
from .dates import Instant
from .expenses import AddExpense, EditExpense
from .ids import MemberId
from .payments import RecordPayment
from .splits import DefineSplit, EditSplitDefinition, ExactShares, SplitWeights

_MAX_AFFECTED_EXPENSES = 1_000

type Change = DefineSplit | AddExpense | RecordPayment | EditSplitDefinition | EditExpense
"""A request to add an expense, record a payment, define a named split, or correct an existing
expense or split definition.
"""


@dataclass(frozen=True)
class Edit:
    """One accepted change, its recorder, and its caller-supplied recording instant.

    by identifies the Circle member who submitted the change. For a payment, the
    recorder can differ from both the sender and the recipient. change preserves
    the request as it was accepted, including when a later edit corrects its terms.
    """

    by: MemberId
    change: Change
    recorded_at: Instant


def _require_unique(keys: Sequence[Hashable], description: str) -> None:
    """Raise `RuleViolation` if the same key appears more than once."""
    if len(set(keys)) != len(keys):
        raise RuleViolation(f"Duplicate {description} in this circle.")


@dataclass(frozen=True)
class _Ledger:
    """The records and edit history of one immutable snapshot."""

    definitions: tuple[DefineSplit, ...] = ()
    expenses: tuple[AddExpense, ...] = ()
    payments: tuple[RecordPayment, ...] = ()
    history: tuple[Edit, ...] = ()

    def apply(self, edit: Edit) -> _Ledger:
        """Return the revised records and append the original edit to their history."""
        change = edit.change
        match change:
            case DefineSplit():
                self._check_split_change(change)
                updated = replace(self, definitions=(*self.definitions, change))
            case EditSplitDefinition():
                updated = self._correct_split_definition(change)
            case AddExpense():
                updated = replace(self, expenses=(*self.expenses, change))
            case EditExpense():
                updated = self._correct_expense(change)
            case RecordPayment():
                updated = replace(self, payments=(*self.payments, change))
            case _:
                assert_never(change)
        return replace(updated, history=(*self.history, edit))

    def _check_split_change(self, terms: DefineSplit) -> None:
        """Count expenses in the definition's period before calculating any rounded shares."""
        end = min(
            (
                d.effective_on
                for d in self.definitions
                if d.split_id == terms.split_id and d.effective_on > terms.effective_on
            ),
            default=None,
        )
        affected = 0
        for expense in self.expenses:
            if expense.split != terms.split_id or expense.date < terms.effective_on:
                continue
            if end is not None and expense.date >= end:
                continue
            affected += 1
            if affected > _MAX_AFFECTED_EXPENSES:
                raise RuleViolation(
                    f"A named split change cannot affect more than {_MAX_AFFECTED_EXPENSES:,} expenses."
                )

    def _correct_split_definition(self, change: EditSplitDefinition) -> _Ledger:
        """Revise the matching split and definition in its original position."""
        definitions = list(self.definitions)
        for index, terms in enumerate(definitions):
            if (terms.split_id, terms.definition_id) == (change.split_id, change.definition_id):
                self._check_split_change(terms)
                definitions[index] = replace(terms, weights=change.weights)
                return replace(self, definitions=tuple(definitions))
        raise RuleViolation(
            f"Split {change.split_id!r} has no definition {change.definition_id!r}."
        )

    def _correct_expense(self, change: EditExpense) -> _Ledger:
        """Replace the expense at its original position with the revised terms."""
        expenses = list(self.expenses)
        for index, expense in enumerate(expenses):
            if expense.expense_id == change.expense_id:
                expenses[index] = change._apply_to(expense)
                return replace(self, expenses=tuple(expenses))
        raise RuleViolation(f"Expense {change.expense_id!r} does not exist in this circle.")

    def validate(self, members: Mapping[MemberId, str]) -> None:
        _require_unique([d.definition_id for d in self.definitions], "definition ID")
        _require_unique([(d.split_id, d.effective_on) for d in self.definitions], "split and date")
        _require_unique([e.expense_id for e in self.expenses], "expense ID")
        _require_unique([p.payment_id for p in self.payments], "payment ID")
        for definition in self.definitions:
            if not definition.weights.keys() <= members.keys():
                raise RuleViolation("Every split participant must belong to the circle.")
        for expense in self.expenses:
            if not expense.contributions_cents.keys() <= members.keys():
                raise RuleViolation("Every contributor must belong to the circle.")
            # Named participants are checked on their definition above.
            split = expense.resolve_split(self.definitions)
            match split:
                case DefineSplit():
                    continue
                case (SplitWeights() as participants) | ExactShares(amounts=participants):
                    if not participants.keys() <= members.keys():
                        raise RuleViolation("Every split participant must belong to the circle.")
                case _:
                    assert_never(split)
        for payment in self.payments:
            if payment.sender not in members or payment.recipient not in members:
                raise RuleViolation("Both payment members must belong to the circle.")


@dataclass(frozen=True)
class Circle:
    """An immutable snapshot of one Circle with fixed members and its own ledger.

    All contributors, split participants, payment parties, and recorders belong to this
    Circle. Expense, payment, and definition IDs are each unique within their own
    kind here. Two Circles can use the same IDs and settle independently.
    """

    name: str
    members: frozendict[MemberId, str]
    _ledger: _Ledger = field(kw_only=True)

    @staticmethod
    def create(name: str, members: Mapping[MemberId, str]) -> Circle:
        """Start a Circle with its founding members and an empty history. The Circle copies
        the mapping of member IDs to display names and fixes membership at creation.
        """
        return Circle(name, frozendict(members), _ledger=_Ledger())

    def __post_init__(self) -> None:
        self._ledger.validate(self.members)

    @property
    def definitions(self) -> tuple[DefineSplit, ...]:
        """The current dated definitions in the order they were added. Correcting a
        definition updates its terms in the same position.
        """
        return self._ledger.definitions

    @property
    def expenses(self) -> tuple[AddExpense, ...]:
        """The current expenses in the order they were added. A correction keeps the
        expense in its original position with its revised cost, contributions and split.
        """
        return self._ledger.expenses

    @property
    def payments(self) -> tuple[RecordPayment, ...]:
        """Ordinary payments and forgiveness in acceptance order. An expense
        or split correction preserves each payment's recorded amount.
        """
        return self._ledger.payments

    @property
    def history(self) -> tuple[Edit, ...]:
        """Every accepted change in acceptance order, including corrections. Two edits with
        the same recording instant still occupy separate positions.
        """
        return self._ledger.history

    def with_change(self, change: Change, *, by: MemberId, recorded_at: Instant) -> Circle:
        """Return a new snapshot with one accepted change appended to its history.

        Any Circle member can submit a supported change. by identifies that member and
        recorded_at supplies the recording instant. If a rule fails, the call raises
        RuleViolation and the original snapshot keeps its records and history.

        Adding or correcting a named split definition may affect at most 1,000
        existing expenses, including those whose rounded shares stay the same.

        >>> from datetime import UTC, date, datetime
        >>> from tabacus_rules import CalendarDate, Circle, Instant, MemberId
        >>> from tabacus_rules import PaymentId, PositiveCents, RecordPayment
        >>> jo, maya = MemberId(1), MemberId(2)
        >>> home = Circle.create("Home", {jo: "Jo", maya: "Maya"})
        >>> day = CalendarDate(date(2026, 9, 12))
        >>> sent = RecordPayment(PaymentId("rent"), day, jo, maya, PositiveCents(400))
        >>> recorded = Instant(datetime(2026, 9, 13, 9, tzinfo=UTC))
        >>> updated = home.with_change(sent, by=maya, recorded_at=recorded)
        >>> len(home.history), len(updated.history)
        (0, 1)
        >>> updated.payments[0].sender == jo and updated.history[0].by == maya
        True
        """
        if by not in self.members:
            raise RuleViolation("The editor must belong to the circle.")
        edit = Edit(by=by, change=change, recorded_at=recorded_at)
        return replace(self, _ledger=self._ledger.apply(edit))
