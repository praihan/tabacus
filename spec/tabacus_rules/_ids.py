"""Each ID identifies a member, agreement, or record within a Circle.

- Each kind of ID has its own set of values in each Circle. Different
  kinds and different Circles can use the same value.
- A member, agreement, or record keeps its original ID wherever it
  appears, including in the edit history.
- Member IDs break ties in rounding and settlement. Effective dates
  determine when split terms apply. History follows the order in which
  the Circle accepts changes.
"""

from typing import NewType

MemberId = NewType("MemberId", int)
"""A member ID identifies one person's place in a Circle.

- The same ID identifies a member as payer, split participant, payment
  sender or recipient, and recorder of an edit.
- Lower member IDs take priority when fractional remainders tie.
- Among equally short settlement plans, Tabacus compares the sorted
  transfers by sender ID, recipient ID, then amount in cents.
"""

SplitId = NewType("SplitId", str)
"""A split ID identifies one named sharing agreement throughout its lifetime.

- Every dated definition of the agreement has the same split ID.
- A bill refers to that split ID. Its bill date selects the latest
  definition effective on or before that date.
"""

DefinitionId = NewType("DefinitionId", str)
"""A definition ID identifies one dated set of terms for a named split.

- Each definition has its own ID, unique across all splits in the Circle.
- A split has at most one definition starting on any given date.
- Editing participants or weights preserves the definition ID.
  Terms that start on a new date have their own definition ID.
"""

ExpenseId = NewType("ExpenseId", str)
"""An expense ID identifies one merchant bill in a Circle.

- Distinct bills have distinct expense IDs, even when their details match.
- Recalculating a bill's shares preserves the ID used to look up its
  breakdown.
"""

PaymentId = NewType("PaymentId", str)
"""A payment ID identifies one recorded transfer between Circle members.

- Distinct transfers have distinct IDs, even when their sender,
  recipient, date, and amount match.
- Recalculating bill shares preserves the payment and its ID.
"""
