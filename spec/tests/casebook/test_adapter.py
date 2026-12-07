"""Compare Casebook's snapshots and edit history with the direct financial rules API."""

from datetime import UTC, date, datetime

import tabacus_rules as rules
from casebook.execution import run
from casebook.execution.tabacus import Ledger
from scenarios.fixtures.september_rent_60_40 import settled_september_rent
from scenarios.splits.test_corrections import case_correct_settled_rent


def test_rent_correction_matches_the_direct_api_before_and_after_the_edit() -> None:
    maya, jo = rules.MemberId(1), rules.MemberId(2)
    rent = rules.SplitId("rent")
    terms = rules.DefinitionId("rent-september")
    home = rules.Circle.create("Home", {maya: "Maya", jo: "Jo"})
    home = home.with_change(
        rules.DefineSplit(
            rent,
            terms,
            rules.CalendarDate(date(2026, 9, 1)),
            rules.SplitWeights({maya: rules.ShareWeight(3), jo: rules.ShareWeight(2)}),
        ),
        by=maya,
        recorded_at=rules.Instant(datetime(2026, 9, 1, 16, tzinfo=UTC)),
    )
    home = home.with_change(
        rules.AddExpense(
            rules.ExpenseId("september-rent"),
            rules.CalendarDate(date(2026, 9, 28)),
            rules.NonNegativeCents(100_000),
            maya,
            rent,
        ),
        by=maya,
        recorded_at=rules.Instant(datetime(2026, 9, 28, 18, tzinfo=UTC)),
    )
    settled = home.with_change(
        rules.RecordPayment(
            rules.PaymentId("jo-paid-september-rent"),
            rules.CalendarDate(date(2026, 9, 29)),
            jo,
            maya,
            rules.PositiveCents(40_000),
        ),
        by=jo,
        recorded_at=rules.Instant(datetime(2026, 10, 1, 17, tzinfo=UTC)),
    )
    corrected = settled.with_change(
        rules.EditSplitDefinition(
            terms,
            rules.SplitWeights({maya: rules.ShareWeight(1), jo: rules.ShareWeight(1)}),
        ),
        by=maya,
        recorded_at=rules.Instant(datetime(2026, 11, 3, 18, 15, tzinfo=UTC)),
    )

    before = run(settled_september_rent)
    after = run(case_correct_settled_rent)
    assert before.passed and after.passed
    assert before.final[None] == Ledger(settled).snapshot
    assert after.final[None] == Ledger(corrected).snapshot
