"""A Circle keeps its own members, records, and edit history.

- `Circle.create(name, members)` starts a Circle with its founding members
  and no ledger entries.
- A member submits a `Change` through `circle.with_change`. Each accepted change
  produces a new snapshot with an `Edit` naming the recorder and recording time.
"""

from collections.abc import Hashable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import assert_never

from ._dates import Instant
from ._errors import RuleViolation
from ._ids import MemberId
from .expenses import AddExpense, EditExpenseCharge
from .payments import RecordPayment
from .splits import DefineSplit, EditSplitDefinition

type Change = DefineSplit | AddExpense | RecordPayment | EditSplitDefinition | EditExpenseCharge
"""A change is one member's request to update a Circle.

- An expense or payment records money a member paid.
- A charge correction revises an existing bill and its payer amounts.
- A split definition sets terms from a given date. An edit to an
  existing definition changes the terms for the period it covers.
"""


@dataclass(frozen=True)
class Edit:
    """An edit records one accepted change and the member who submitted it.

    - `by` identifies the recorder. `change` holds what they submitted.
      If Jo records a payment Sol sent to Uma, Jo is the recorder, Sol is
      the sender, and Uma is the recipient.
    - `recorded_at` is the caller-supplied instant when this change was
      accepted. Two edits can have the same recording time.
    - History follows the order in which the Circle accepted its changes.
      A May bill entered in June appears at the end of the history when
      entered. Its May bill date still determines which split applies.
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

    def validate(self, members: Mapping[MemberId, str]) -> None:
        _require_unique([d.definition_id for d in self.definitions], "definition ID")
        _require_unique([(d.split_id, d.effective_on) for d in self.definitions], "split and date")
        _require_unique([e.expense_id for e in self.expenses], "expense ID")
        _require_unique([p.payment_id for p in self.payments], "payment ID")
        for definition in self.definitions:
            if not definition.shares.keys() <= members.keys():
                raise RuleViolation("Every split participant must belong to the circle.")
        for expense in self.expenses:
            if not expense.contributions.keys() <= members.keys():
                raise RuleViolation("The payer must belong to the circle.")
            _, weights = expense.split_terms(self.definitions)
            if not weights.keys() <= members.keys():
                raise RuleViolation("Every split participant must belong to the circle.")
        for payment in self.payments:
            if payment.sender not in members or payment.recipient not in members:
                raise RuleViolation("Both payment members must belong to the circle.")


@dataclass(frozen=True)
class Circle:
    """A Circle is an ongoing group with fixed membership and its own balances.

    - Membership is fixed at creation. Every bill payer, split participant,
      payment sender, and payment recipient belongs to the Circle.
    - Each definition, expense, and payment has a unique ID within its kind
      in this Circle.
    - A named split has at most one definition starting on a given date.
      Each bill using a named split has a definition in effect on the bill date.

    Sol and Uma belong to both Garden and Kitchen. A $4 payment from Sol
    to Uma in Garden counts only toward their Garden balances.
    """

    name: str
    members: frozendict[MemberId, str]
    _ledger: _Ledger = field(kw_only=True)

    @staticmethod
    def create(name: str, members: Mapping[MemberId, str]) -> Circle:
        """Start a Circle with the supplied members and no entries or edit history."""
        return Circle(name, frozendict(members), _ledger=_Ledger())

    def __post_init__(self) -> None:
        self._ledger.validate(self.members)

    @property
    def definitions(self) -> tuple[DefineSplit, ...]:
        return self._ledger.definitions

    @property
    def expenses(self) -> tuple[AddExpense, ...]:
        return self._ledger.expenses

    @property
    def payments(self) -> tuple[RecordPayment, ...]:
        return self._ledger.payments

    @property
    def history(self) -> tuple[Edit, ...]:
        return self._ledger.history

    def with_change(self, change: Change, *, by: MemberId, recorded_at: Instant) -> Circle:
        """Record one change and return the resulting Circle snapshot.

        - `by` identifies the Circle member submitting the change. Any member
          can submit any supported change.
        - The caller supplies `recorded_at`. Applying the same change to the
          same snapshot with the same recorder and instant gives the same result.
        - An accepted change adds exactly one edit to the new snapshot. The
          original snapshot keeps its earlier records and history.
        - A change that breaks a rule raises `RuleViolation`. Only accepted
          changes appear in the Circle's records and history.
        """
        if by not in self.members:
            raise RuleViolation("The editor must belong to the circle.")
        ledger = self._ledger
        edit = Edit(by=by, change=change, recorded_at=recorded_at)
        history = (*ledger.history, edit)

        match change:
            case DefineSplit():
                updated = replace(
                    ledger, definitions=(*ledger.definitions, change), history=history
                )
            case EditSplitDefinition(definition_id=target_id, shares=shares):
                for index, current in enumerate(ledger.definitions):
                    if current.definition_id == target_id:
                        edited = replace(current, shares=shares)
                        definitions = (
                            *ledger.definitions[:index],
                            edited,
                            *ledger.definitions[index + 1 :],
                        )
                        updated = replace(ledger, definitions=definitions, history=history)
                        break
                else:
                    raise RuleViolation("The split definition to edit does not exist.")
            case AddExpense():
                updated = replace(ledger, expenses=(*ledger.expenses, change), history=history)
            case EditExpenseCharge():
                for index, bill in enumerate(ledger.expenses):
                    if bill.expense_id == change.expense_id:
                        expenses = (
                            *ledger.expenses[:index],
                            change._apply_to(bill),
                            *ledger.expenses[index + 1 :],
                        )
                        updated = replace(ledger, expenses=expenses, history=history)
                        break
                else:
                    raise RuleViolation(
                        f"Bill {change.expense_id!r} does not exist in this circle."
                    )
            case RecordPayment():
                updated = replace(ledger, payments=(*ledger.payments, change), history=history)
            case _:
                assert_never(change)

        return replace(self, _ledger=updated)
