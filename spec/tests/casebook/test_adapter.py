"""Compare Casebook's snapshots and edit history with the direct financial rules API."""

from datetime import UTC, date, datetime

import tabacus_rules as rules
from casebook import (
    Steps,
    cents,
    day,
    dollars,
    exact_shares,
    expect,
    expense,
    group,
    instant,
    named_split,
    scenario,
)
from casebook.execution import run
from casebook.execution.adapter import CircleAdapter
from casebook.results import CheckResult
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import (
    rent,
    september_expense,
    september_rent_due,
    september_rent_terms,
    settled_september_rent,
)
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
            rent,
            terms,
            rules.SplitWeights({maya: rules.ShareWeight(1), jo: rules.ShareWeight(1)}),
        ),
        by=maya,
        recorded_at=rules.Instant(datetime(2026, 11, 3, 18, 15, tzinfo=UTC)),
    )

    before = run(settled_september_rent)
    after = run(case_correct_settled_rent)
    assert before.passed and after.passed
    assert before.final[None] == CircleAdapter(settled).snapshot
    assert after.final[None] == CircleAdapter(corrected).snapshot


def test_snapshot_keeps_the_dated_rent_definition_and_one_off_lunch_weights() -> None:
    lunch = expense("lunch")
    weights = {maya: 2, jo: 1}

    @scenario(id="test.expense_splits", start=september_rent_due)
    def story() -> Steps:
        """Maya pays for lunch with a one-off split using weights of two and one."""
        yield maya.pays_for(lunch.id, dollars(9), on=day("2026-09-28"), split=weights).recorded_by(
            maya, at=instant("2026-09-28 19:00Z")
        )

    result = run(story)
    assert result.passed
    expenses = result.final[None].expenses
    assert expenses[september_expense.id].split == september_rent_terms
    assert expenses[lunch.id].split == weights
    assert expenses[lunch.id].definition is None


def test_split_replacements_survive_snapshots_and_edit_history() -> None:
    at = instant("2026-10-02 10:00Z")
    amounts = {maya: dollars(600), jo: dollars(400)}
    fixed = exact_shares(amounts)
    amounts.clear()
    weighted = {maya: 3, jo: 2}
    edits = [
        september_expense.correct(final_cost=dollars(1000), split=split).recorded_by(jo, at=at)
        for split in (fixed, weighted, rent)
    ]
    weighted.clear()

    @scenario(id="test.replacement_splits", start=september_rent_due)
    def story() -> Steps:
        """The shares stay the same through three changes of agreement."""
        yield from edits

    result = run(story)
    assert result.passed
    bills = [a.after.expenses[september_expense.id] for a in result.attempts[-3:]]
    assert [bill.split for bill in bills] == [fixed, {maya: 3, jo: 2}, september_rent_terms]
    assert all(bill.shares == {maya: dollars(600), jo: dollars(400)} for bill in bills)
    assert result.final[None].history[-3:] == tuple(edits)


def test_invalid_exact_amounts_are_rejected_at_execution() -> None:
    @scenario(id="test.invalid_exact", start=september_rent_due)
    def story() -> Steps:
        """Casebook can describe invalid splits without losing the attempted edit."""
        yield (
            september_expense.correct(
                final_cost=dollars(1000), split=exact_shares({maya: cents(100_001), jo: cents(-1)})
            )
            .recorded_by(jo, at=instant("2026-10-02 10:00Z"))
            .expect_rejection(
                because="A final cost or exact share must be a nonnegative number of whole cents."
            )
        )

    result = run(story)
    assert result.passed
    attempt = result.attempts[-1]
    assert attempt.after is attempt.before


def test_utilities_cannot_correct_or_claim_rents_definition() -> None:
    utilities = named_split("utilities")
    wrong = utilities.definition(september_rent_terms.id)
    at = instant("2026-10-01 09:00Z")

    @scenario(id="test.split_owner", start=september_rent_due)
    def story() -> Steps:
        """Utilities has its own terms. September rent is split $600/$400."""
        yield (
            utilities.definition("utilities-september")
            .starts_on(day("2026-09-01"), weights={maya: 1, jo: 1})
            .recorded_by(jo, at=at)
        )
        yield expect(september_expense.has_shares({maya: dollars(600), jo: dollars(400)}))
        yield (
            wrong.correct(weights={jo: 1})
            .recorded_by(jo, at=at)
            .expect_rejection(because="Split 'utilities' has no definition 'rent-september'.")
        )
        yield expect(group.has_edit_count(3))
        yield expect(september_expense.has_shares({maya: dollars(600), jo: dollars(400)}))
        yield expect(september_expense.uses_definition(september_rent_terms))
        yield expect(september_expense.uses_definition(wrong))

    result = run(story)
    *earlier, mismatch = result.steps
    assert all(step.passed for step in earlier)
    assert isinstance(mismatch, CheckResult) and not mismatch.passed
    assert mismatch.expected == wrong
    assert mismatch.actual == september_rent_terms
