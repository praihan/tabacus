"""IDs are scoped to one Circle and to the kind of member or entry they identify.

Records keep their IDs through corrections and deletion. Distinct Circles and different
kinds of entry can reuse the same underlying value.

Related design

- [Member identity and order](../design/groups.md#identity)
- [Payment identity](../design/payments.md#duplicates)
"""

from typing import NewType

MemberId = NewType("MemberId", int)
"""Identifies one member throughout a Circle's records. Its integer value breaks ties in
rounding and settlement.
"""

SplitId = NewType("SplitId", str)
"""The ID shared by every dated definition of one named split. An expense can reference this ID
across changes to the terms.
"""

DefinitionId = NewType("DefinitionId", str)
"""The ID of one dated set of terms, unique across splits in its Circle. A correction keeps
this ID even when the effective date changes.
"""

ExpenseId = NewType("ExpenseId", str)
"""The ID of one expense in its Circle. Use the same ID to correct its cost or look up its
current shares.
"""

PaymentId = NewType("PaymentId", str)
"""The ID of one recorded payment in its Circle. Two payments with the same date,
parties, and amount still need distinct IDs.
"""
