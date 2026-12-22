"""A Circle keeps its current records and the history of how they changed.

An expense's date selects its split terms. A payment's date records when
the transfer took place, the agreement took effect or the debt was forgiven.
Edits appear in acceptance order, including when a member records an earlier
expense or payment today.

Every Circle starts with an empty ledger and fixed membership. Each edit
checks only the records it can invalidate. Earlier snapshots remain valid.

Related design

- [Circle membership](../design/groups.md#membership)
- [Ledger entries](../design/ledger.md#rules-for-ledger-entries)
- [Edits](../design/ledger.md#edits)
- [Edit history](../design/ledger.md#history)
- [Named split recalculation limit](../design/splits.md#recalculation-limit)
"""

from collections.abc import KeysView, Mapping
from dataclasses import dataclass, replace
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


@dataclass(frozen=True, slots=True)
class _CircleState:
    """A Circle's fixed membership, current records and accepted edit history."""

    name: str
    members: frozendict[MemberId, str]
    definitions: tuple[DefineSplit, ...] = ()
    expenses: tuple[AddExpense, ...] = ()
    payments: tuple[RecordPayment, ...] = ()
    history: tuple[Edit, ...] = ()

    def apply(self, edit: Edit) -> _CircleState:
        """Check the editor and the proposed change before recording either in history."""
        if edit.by not in self.members:
            raise RuleViolation("The editor must belong to the circle.")
        change = edit.change
        match change:
            case DefineSplit():
                self._validate_new_definition(change)
                updated = replace(self, definitions=(*self.definitions, change))
            case EditSplitDefinition():
                updated = self._correct_split_definition(change)
            case AddExpense():
                if any(e.expense_id == change.expense_id for e in self.expenses):
                    raise RuleViolation("Duplicate expense ID in this circle.")
                self._validate_expense(change)
                updated = replace(self, expenses=(*self.expenses, change))
            case EditExpense():
                updated = self._correct_expense(change)
            case RecordPayment():
                self._validate_payment(change)
                updated = replace(self, payments=(*self.payments, change))
            case _:
                assert_never(change)
        return replace(updated, history=(*self.history, edit))

    def _require_participants(self, participants: KeysView[MemberId]) -> None:
        if not participants <= self.members.keys():
            raise RuleViolation("Every split participant must belong to the circle.")

    def _validate_new_definition(self, terms: DefineSplit) -> None:
        self._check_split_change(terms)
        if any(d.definition_id == terms.definition_id for d in self.definitions):
            raise RuleViolation("Duplicate definition ID in this circle.")
        if any(
            d.split_id == terms.split_id and d.effective_on == terms.effective_on
            for d in self.definitions
        ):
            raise RuleViolation("Duplicate split and date in this circle.")
        self._require_participants(terms.weights.keys())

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

    def _correct_split_definition(self, change: EditSplitDefinition) -> _CircleState:
        """Revise the matching split and definition in its original position."""
        for index, terms in enumerate(self.definitions):
            if (terms.split_id, terms.definition_id) == (change.split_id, change.definition_id):
                if not terms.weights.has_same_proportions(change.weights):
                    self._check_split_change(terms)
                self._require_participants(change.weights.keys())
                definitions = list(self.definitions)
                definitions[index] = replace(terms, weights=change.weights)
                return replace(self, definitions=tuple(definitions))
        raise RuleViolation(
            f"Split {change.split_id!r} has no definition {change.definition_id!r}."
        )

    def _validate_expense(self, expense: AddExpense) -> None:
        """Check a new or corrected expense against the Circle's members and agreements."""
        if not expense.contributions_cents.keys() <= self.members.keys():
            raise RuleViolation("Every contributor must belong to the circle.")
        split = expense.resolve_split(self.definitions)
        match split:
            case DefineSplit():
                # The definition's participants were checked when its terms were accepted.
                return
            case (SplitWeights() as participants) | ExactShares(amounts=participants):
                self._require_participants(participants.keys())
            case _:
                assert_never(split)

    def _correct_expense(self, change: EditExpense) -> _CircleState:
        """Replace the expense at its original position with the revised terms."""
        for index, expense in enumerate(self.expenses):
            if expense.expense_id == change.expense_id:
                revised = change._apply_to(expense)
                self._validate_expense(revised)
                expenses = list(self.expenses)
                expenses[index] = revised
                return replace(self, expenses=tuple(expenses))
        raise RuleViolation(f"Expense {change.expense_id!r} does not exist in this circle.")

    def _validate_payment(self, payment: RecordPayment) -> None:
        if any(p.payment_id == payment.payment_id for p in self.payments):
            raise RuleViolation("Duplicate payment ID in this circle.")
        if payment.sender not in self.members or payment.recipient not in self.members:
            raise RuleViolation("Both payment members must belong to the circle.")


@dataclass(frozen=True, slots=True, init=False)
class Circle:
    """An immutable snapshot of one Circle with fixed members and its own ledger.

    All contributors, split participants, payment parties, and recorders belong to this
    Circle. Expense, payment, and definition IDs are each unique within their own
    kind here. Two Circles can use the same IDs and settle independently.
    """

    _state: _CircleState

    def __init__(self) -> None:
        """Prevent direct construction or replacement with unvalidated records."""
        raise TypeError("Use Circle.create() or circle.with_change().")

    @staticmethod
    def _build(request: tuple[str, Mapping[MemberId, str]] | tuple[Circle, Edit]) -> Circle:
        """Only a founding request or a validated edit can supply the state of a Circle."""
        match request:
            case (str() as name, Mapping() as members):
                state = _CircleState(name, frozendict(members))
            case (Circle() as previous, Edit() as edit):
                state = previous._state.apply(edit)
            case _:
                raise TypeError("Expected founding details or a Circle and an edit.")

        circle = object.__new__(Circle)
        object.__setattr__(circle, "_state", state)
        return circle

    @staticmethod
    def create(name: str, members: Mapping[MemberId, str]) -> Circle:
        """Start a Circle with its founding members and an empty history. The Circle copies
        the mapping of member IDs to display names and fixes membership at creation.
        """
        return Circle._build((name, members))

    @property
    def name(self) -> str:
        """The Circle's display name."""
        return self._state.name

    @property
    def members(self) -> frozendict[MemberId, str]:
        """Member IDs and display names fixed at creation."""
        return self._state.members

    @property
    def definitions(self) -> tuple[DefineSplit, ...]:
        """The current dated definitions in the order they were added. Correcting a
        definition updates its terms in the same position.
        """
        return self._state.definitions

    @property
    def expenses(self) -> tuple[AddExpense, ...]:
        """The current expenses in the order they were added. A correction keeps the
        expense in its original position with its revised cost, contributions and split.
        """
        return self._state.expenses

    @property
    def payments(self) -> tuple[RecordPayment, ...]:
        """Ordinary payments and forgiveness in acceptance order. An expense
        or split correction preserves each payment's recorded amount.
        """
        return self._state.payments

    @property
    def history(self) -> tuple[Edit, ...]:
        """Every accepted change in acceptance order, including corrections. Two edits with
        the same recording instant still occupy separate positions.
        """
        return self._state.history

    def with_change(self, change: Change, *, by: MemberId, recorded_at: Instant) -> Circle:
        """Return a new snapshot with one accepted change appended to its history.

        Any Circle member can submit a supported change. by identifies that member and
        recorded_at supplies the recording instant. If a rule fails, the call raises
        RuleViolation and the original snapshot keeps its records and history.

        Adding or correcting a named split definition may affect at most 1,000
        existing expenses. An expense counts if its definition, participants or
        proportions change, even if its rounded shares stay the same.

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
        return Circle._build((self, Edit(by=by, change=change, recorded_at=recorded_at)))
