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
- [Debt forgiveness](../design/payments.md#debt-forgiveness)
"""

from collections.abc import KeysView, Mapping
from dataclasses import dataclass, replace
from typing import assert_never

from ._errors import RuleViolation
from ._tally import _tally
from .dates import Instant
from .expenses import AddExpense, DeleteExpense, EditExpense
from .ids import MemberId
from .payments import DeletePayment, EditPayment, RecordPayment
from .splits import (
    DefineSplit,
    DeleteSplitDefinition,
    EditSplitDefinition,
    ExactShares,
    SplitWeights,
    _validate_split_change,
)

type Change = (
    AddExpense
    | EditExpense
    | DeleteExpense
    | RecordPayment
    | EditPayment
    | DeletePayment
    | DefineSplit
    | EditSplitDefinition
    | DeleteSplitDefinition
)
"""One addition, correction or deletion in the Circle's ledger."""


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
            case DefineSplit() | EditSplitDefinition() | DeleteSplitDefinition():
                updated = self._change_definition(change)
            case AddExpense() | EditExpense() | DeleteExpense():
                updated = self._change_expense(change)
            case RecordPayment() | EditPayment() | DeletePayment():
                updated = self._change_payment(change)
            case _:
                assert_never(change)
        return replace(updated, history=(*self.history, edit))

    def _require_participants(self, participants: KeysView[MemberId]) -> None:
        if not participants <= self.members.keys():
            raise RuleViolation("Every split participant must belong to the circle.")

    def _change_definition(
        self, change: DefineSplit | EditSplitDefinition | DeleteSplitDefinition
    ) -> _CircleState:
        """Validate the target and proposed agreement before counting affected expenses."""
        split_id, key = change.split_id, change.definition_id
        definitions = list(self.definitions)
        previous = None
        if isinstance(change, DefineSplit):
            if any(
                isinstance(e.change, DefineSplit) and e.change.definition_id == key
                for e in self.history
            ):
                raise RuleViolation("Duplicate definition ID in this circle.")
            index = len(definitions)
            proposed = change
        else:
            for index, terms in enumerate(definitions):
                if terms.split_id == split_id and terms.definition_id == key:
                    previous = definitions.pop(index)
                    break
            else:
                raise RuleViolation(f"Split {split_id!r} has no definition {key!r}.")
            proposed = (
                change._apply_to(previous) if isinstance(change, EditSplitDefinition) else None
            )

        other_dates = [d.effective_on for d in definitions if d.split_id == split_id]
        if proposed is not None:
            if proposed.effective_on in other_dates:
                raise RuleViolation("Duplicate split and date in this circle.")
            self._require_participants(proposed.weights.keys())
            definitions.insert(index, proposed)
        _validate_split_change(
            split_id,
            other_dates=other_dates,
            previous=previous,
            proposed=proposed,
            expenses=((e.expense_id, e.date) for e in self.expenses if e.split == split_id),
        )
        return replace(self, definitions=tuple(definitions))

    def _change_expense(self, change: AddExpense | EditExpense | DeleteExpense) -> _CircleState:
        if isinstance(change, AddExpense):
            if any(
                isinstance(e.change, AddExpense) and e.change.expense_id == change.expense_id
                for e in self.history
            ):
                raise RuleViolation("Duplicate expense ID in this circle.")
            self._validate_expense(change)
            return replace(self, expenses=(*self.expenses, change))

        for index, expense in enumerate(self.expenses):
            if expense.expense_id == change.expense_id:
                expenses = list(self.expenses)
                if isinstance(change, DeleteExpense):
                    del expenses[index]
                else:
                    revised = change._apply_to(expense)
                    self._validate_expense(revised)
                    expenses[index] = revised
                return replace(self, expenses=tuple(expenses))
        raise RuleViolation(f"Expense {change.expense_id!r} does not exist in this circle.")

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

    def _change_payment(self, change: RecordPayment | EditPayment | DeletePayment) -> _CircleState:
        if isinstance(change, RecordPayment):
            if any(
                isinstance(e.change, RecordPayment) and e.change.payment_id == change.payment_id
                for e in self.history
            ):
                raise RuleViolation("Duplicate payment ID in this circle.")
            self._validate_payment(change)
            return replace(self, payments=(*self.payments, change))

        for index, payment in enumerate(self.payments):
            if payment.payment_id == change.payment_id:
                payments = list(self.payments)
                if isinstance(change, DeletePayment):
                    del payments[index]
                else:
                    revised = change._apply_to(payment)
                    self._validate_payment(revised, previous=payment)
                    payments[index] = revised
                return replace(self, payments=tuple(payments))
        raise RuleViolation(f"Payment {change.payment_id!r} does not exist in this circle.")

    def _validate_payment(
        self, payment: RecordPayment, *, previous: RecordPayment | None = None
    ) -> None:
        if payment.sender not in self.members or payment.recipient not in self.members:
            raise RuleViolation("Both payment members must belong to the circle.")
        if not payment._requires_forgiveness_check(previous):
            return
        balances, _ = _tally(
            members=self.members,
            definitions=self.definitions,
            expenses=self.expenses,
            payments=self.payments,
            excluding=previous,
        )
        debt = -balances[payment.sender]
        credit = balances[payment.recipient]
        if payment.amount_cents > min(debt, credit):
            raise RuleViolation("Forgiveness exceeds the current debt or available credit.")


@dataclass(frozen=True, slots=True, init=False)
class Circle:
    """An immutable snapshot of one Circle with fixed members and its own ledger.

    All contributors, split participants, payment parties, and recorders belong to this
    Circle. Expense, payment, and definition IDs are each unique within their own
    kind here, even after deletion. Two Circles can use the same IDs and settle independently.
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
        expense in its original position even when it moves to another date.
        """
        return self._state.expenses

    @property
    def payments(self) -> tuple[RecordPayment, ...]:
        """Current payments in original acceptance order. A correction replaces the
        payment in place. A deletion leaves the original entry in history only.
        """
        return self._state.payments

    @property
    def history(self) -> tuple[Edit, ...]:
        """Every accepted addition, correction and deletion in acceptance order. Two edits with
        the same recording instant still occupy separate positions.
        """
        return self._state.history

    def with_change(self, change: Change, *, by: MemberId, recorded_at: Instant) -> Circle:
        """Return a new snapshot with one accepted change appended to its history.

        Any Circle member can submit a supported change. by identifies that member and
        recorded_at supplies the recording instant. If a rule fails, the call raises
        RuleViolation and the original snapshot keeps its records and history.

        Any change to a named split definition may affect at most 1,000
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
