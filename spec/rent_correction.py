"""This example shows how a rent split edit can reopen a settled balance.

- `rent_correction` returns the Circle snapshots before and after
  the edit.
- `tabacus.explore` shows the bill shares, member balances, and
  suggested payments for either snapshot.
"""

from datetime import UTC, date, datetime

from tabacus import (
    AddExpense,
    CalendarDate,
    Circle,
    DefineSplit,
    DefinitionId,
    EditSplitDefinition,
    ExpenseId,
    Instant,
    MemberId,
    NonNegativeCents,
    PaymentId,
    PositiveCents,
    RecordPayment,
    ShareWeight,
    SplitId,
    SplitWeights,
)

MAYA, JO = MemberId(1), MemberId(2)
RENT = SplitId("rent")
SEPTEMBER = DefinitionId("rent-september")
RENT_BILL = ExpenseId("september-rent")


def rent_correction() -> tuple[Circle, Circle]:
    """Return the settled rent snapshot followed by the snapshot after the split edit.

    - Maya pays $1,000 for September rent. The original agreement gives
      Maya three shares ($600) and Jo two ($400). Jo sends Maya $400.
      Both members are settled in the first snapshot.
    - Jo records her September 29 payment on October 1. On November 3,
      Maya edits September's definition to give them equal shares. Each
      person's share of the same bill is now $500. Jo's $400 payment still
      counts, so the second snapshot shows $100 due from Jo to Maya.
    """
    home = Circle.create(name="Home", members={MAYA: "Maya", JO: "Jo"})
    home = home.with_change(
        DefineSplit(
            split_id=RENT,
            definition_id=SEPTEMBER,
            effective_on=CalendarDate(date(2026, 9, 1)),
            shares=SplitWeights({MAYA: ShareWeight(3), JO: ShareWeight(2)}),
        ),
        by=MAYA,
        recorded_at=Instant(datetime(2026, 9, 1, 16, 0, tzinfo=UTC)),
    )

    # Maya pays the full $1,000. The bill references Rent, so its date
    # determines which definition to use whenever we explore the circle.
    home = home.with_change(
        AddExpense(
            expense_id=RENT_BILL,
            date=CalendarDate(date(2026, 9, 28)),
            charge_cents=NonNegativeCents(100_000),
            paid_by=MAYA,
            split_id=RENT,
        ),
        by=MAYA,
        recorded_at=Instant(datetime(2026, 9, 28, 18, 0, tzinfo=UTC)),
    )
    settled = home.with_change(
        RecordPayment(
            payment_id=PaymentId("jo-paid-september-rent"),
            date=CalendarDate(date(2026, 9, 29)),
            sender=JO,
            recipient=MAYA,
            amount_cents=PositiveCents(40_000),
        ),
        by=JO,
        recorded_at=Instant(datetime(2026, 10, 1, 17, 0, tzinfo=UTC)),
    )

    # Correct September itself. Jo's $400 payment is still a fact. Her
    # revised $500 share leaves $100 due to Maya in the corrected snapshot.
    corrected = settled.with_change(
        EditSplitDefinition(
            definition_id=SEPTEMBER,
            shares=SplitWeights({MAYA: ShareWeight(1), JO: ShareWeight(1)}),
        ),
        by=MAYA,
        recorded_at=Instant(datetime(2026, 11, 3, 18, 15, tzinfo=UTC)),
    )
    return settled, corrected
