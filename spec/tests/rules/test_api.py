"""Python API contracts for the in-memory model. User-facing stories live in Casebook."""

import copy
import dataclasses
import unittest
from datetime import UTC, date, datetime, timedelta, timezone
from unittest.mock import patch

from tabacus_rules import (
    AddExpense,
    CalendarDate,
    Circle,
    DefineSplit,
    DefinitionId,
    Edit,
    EditExpense,
    EditSplitDefinition,
    ExactShares,
    ExpenseId,
    Instant,
    MemberId,
    NonNegativeCents,
    PaymentId,
    PositiveCents,
    RecordPayment,
    RuleViolation,
    ShareWeight,
    SignedCents,
    SplitId,
    SplitWeights,
    SuggestedPayment,
    explore,
)

maya, jo = MemberId(1), MemberId(2)
RECORDED_AT = Instant(datetime(2026, 11, 3, 18, 15, tzinfo=UTC))


class CircleRules(unittest.TestCase):
    def test_new_circle_starts_with_its_members_and_no_entries(self) -> None:
        members = {maya: "Maya", jo: "Jo"}
        home = Circle.create("Home", members)
        members.clear()

        self.assertEqual(home.name, "Home")
        self.assertEqual(home.members, {maya: "Maya", jo: "Jo"})
        self.assertEqual(home.definitions, ())
        self.assertEqual(home.expenses, ())
        self.assertEqual(home.payments, ())
        self.assertEqual(home.history, ())

    def test_factory_rejects_supplied_records_and_history(self) -> None:
        for field in ("definitions", "expenses", "payments", "history", "_ledger", "_state"):
            with self.subTest(field=field), self.assertRaises(TypeError):
                Circle.create("Home", {maya: "Maya"}, **{field: ()})

    def test_neither_constructor_nor_builder_accepts_assembled_state(self) -> None:
        home = Circle.create("Home", {maya: "Maya"})
        self.assertRaises(TypeError, Circle)
        self.assertRaises(TypeError, Circle, home._state)
        self.assertRaises(TypeError, Circle, _state=home._state)
        self.assertRaises(TypeError, Circle._build, home._state)
        self.assertRaises(TypeError, Circle._build, (home, home._state))

    def test_builder_checks_both_the_editor_and_the_edit(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        payment = RecordPayment(
            PaymentId("rent"), CalendarDate(date(2026, 9, 12)), jo, maya, PositiveCents(40_000)
        )
        with self.assertRaisesRegex(RuleViolation, "The editor must belong"):
            Circle._build((home, Edit(MemberId(99), payment, RECORDED_AT)))
        edit = Edit(jo, payment, RECORDED_AT)
        paid = Circle._build((home, edit))
        with self.assertRaisesRegex(RuleViolation, "Duplicate payment ID"):
            Circle._build((paid, edit))
        self.assertEqual(home.history, ())
        self.assertEqual(paid.history, (edit,))

    def test_replacement_cannot_swap_members_or_state(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        payment = RecordPayment(
            PaymentId("rent"), CalendarDate(date(2026, 9, 12)), jo, maya, PositiveCents(40_000)
        )
        paid = home.with_change(payment, by=jo, recorded_at=RECORDED_AT)
        for replace in (dataclasses.replace, copy.replace):
            with self.subTest(module=replace.__module__, field="members"):
                self.assertRaises(TypeError, replace, paid, members=frozendict({maya: "Maya"}))
            with self.subTest(module=replace.__module__, field="state"):
                self.assertRaises(TypeError, replace, paid, _state=home._state)

    def test_with_change_returns_a_new_snapshot_with_one_edit(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        payment = RecordPayment(
            PaymentId("rent"), CalendarDate(date(2026, 9, 29)), jo, maya, PositiveCents(40_000)
        )
        updated = home.with_change(payment, by=jo, recorded_at=RECORDED_AT)

        self.assertEqual(updated.payments, (payment,))
        self.assertEqual(updated.history, (Edit(jo, payment, RECORDED_AT),))
        self.assertEqual(home.payments, ())
        self.assertEqual(home.history, ())


class CalendarDateRules(unittest.TestCase):
    def test_calendar_days_are_ordered_and_reject_timestamps(self) -> None:
        self.assertLess(CalendarDate(date(2026, 9, 30)), CalendarDate(date(2026, 10, 1)))
        for timestamp in (datetime(2026, 9, 1), datetime(2026, 9, 1, 0, 30, tzinfo=UTC)):
            with self.subTest(timestamp=timestamp), self.assertRaises(RuleViolation):
                CalendarDate(timestamp)


class EditHistoryRules(unittest.TestCase):
    def test_instant_normalizes_equivalent_times_to_utc(self) -> None:
        west = timezone(-timedelta(hours=8))
        local = Instant(datetime(2026, 9, 30, 17, 30, tzinfo=west))
        expected = Instant(datetime(2026, 10, 1, 1, 30, tzinfo=UTC))
        self.assertEqual(local, expected)
        self.assertIs(local.value.tzinfo, UTC)

    def test_instant_rejects_a_time_without_a_timezone(self) -> None:
        with self.assertRaises(RuleViolation):
            Instant(datetime(2026, 9, 1))


class SignedCentsRules(unittest.TestCase):
    def test_contributions_preserve_the_sign_and_can_be_reused(self) -> None:
        for value in (-1, 0, 1):
            with self.subTest(value=value):
                amount = SignedCents(value)
                self.assertEqual(amount, value)
                self.assertIs(SignedCents(amount), amount)

    def test_contributions_reject_booleans_and_other_amount_types(self) -> None:
        for value in (True, False, NonNegativeCents(0), PositiveCents(1), ShareWeight(1)):
            with self.subTest(value=value), self.assertRaises(RuleViolation):
                SignedCents(value)


class PositiveCentsRules(unittest.TestCase):
    def test_one_cent_is_valid_and_rewrapping_preserves_the_value(self) -> None:
        cent = PositiveCents(1)
        self.assertEqual(cent, 1)
        self.assertIs(PositiveCents(cent), cent)

    def test_payment_amount_rejects_invalid_integers(self) -> None:
        for value in (0, -1, True, False, ShareWeight(2)):
            with self.subTest(value=value), self.assertRaises(RuleViolation):
                PositiveCents(value)


class NonNegativeCentsRules(unittest.TestCase):
    def test_zero_is_valid_and_rewrapping_preserves_the_value(self) -> None:
        zero = NonNegativeCents(0)
        self.assertIs(NonNegativeCents(zero), zero)

    def test_invalid_bill_totals_raise_rule_violation(self) -> None:
        for value in (-1, False, True, PositiveCents(1)):
            with self.subTest(value=value), self.assertRaises(RuleViolation):
                NonNegativeCents(value)


class ShareWeightRules(unittest.TestCase):
    def test_only_positive_whole_weights_are_valid(self) -> None:
        one = ShareWeight(1)
        self.assertEqual(one, 1)
        self.assertIs(ShareWeight(one), one)
        for value in (0, -1, False, True, NonNegativeCents(1)):
            with self.subTest(value=value), self.assertRaises(RuleViolation):
                ShareWeight(value)


class SplitWeightsRules(unittest.TestCase):
    def test_weights_compare_and_hash_by_member_and_share_count(self) -> None:
        original = {maya: ShareWeight(3), jo: ShareWeight(2)}
        weights = SplitWeights(original)
        reordered = SplitWeights({jo: ShareWeight(2), maya: ShareWeight(3)})
        original.clear()

        self.assertEqual(weights, {maya: ShareWeight(3), jo: ShareWeight(2)})
        self.assertEqual(weights, reordered)
        self.assertEqual(hash(weights), hash(reordered))
        self.assertEqual(weights[maya], ShareWeight(3))


class ExactSharesRules(unittest.TestCase):
    def test_amounts_are_copied_and_keep_zero_shares(self) -> None:
        amounts = {maya: NonNegativeCents(0), jo: NonNegativeCents(101)}
        split = ExactShares(amounts)
        amounts.clear()

        self.assertEqual(split.amounts, {maya: 0, jo: 101})
        self.assertNotEqual(split, ExactShares({jo: NonNegativeCents(101)}))

    def test_an_empty_split_is_invalid_even_for_a_free_expense(self) -> None:
        with self.assertRaisesRegex(RuleViolation, "at least one participant"):
            ExactShares({})

    def test_zero_share_still_requires_circle_membership(self) -> None:
        home = Circle.create("Home", {maya: "Maya"})
        free = NonNegativeCents(0)
        bill = AddExpense(
            ExpenseId("sample"),
            CalendarDate(date(2026, 9, 1)),
            free,
            maya,
            split=ExactShares({maya: free, jo: free}),
        )
        with self.assertRaisesRegex(RuleViolation, "Every split participant"):
            home.with_change(bill, by=maya, recorded_at=RECORDED_AT)


class SettlementRules(unittest.TestCase):
    """Value-type invariants of suggested payments."""

    def test_a_suggested_payment_requires_two_distinct_members(self) -> None:
        with self.assertRaisesRegex(RuleViolation, "two distinct members"):
            SuggestedPayment(maya, maya, PositiveCents(100))


class SnapshotRules(unittest.TestCase):
    def test_a_definition_id_is_unique_even_across_different_named_splits(self) -> None:
        home = Circle.create("Home", {maya: "Maya"})
        day = CalendarDate(date(2026, 9, 1))
        weights = SplitWeights({maya: ShareWeight(1)})
        rent = DefineSplit(SplitId("rent"), DefinitionId("initial"), day, weights)
        home = home.with_change(rent, by=maya, recorded_at=RECORDED_AT)
        meals = DefineSplit(SplitId("meals"), rent.definition_id, day, weights)
        with self.assertRaisesRegex(RuleViolation, "Duplicate definition ID"):
            home.with_change(meals, by=maya, recorded_at=RECORDED_AT)

    def test_edits_skip_split_resolution_for_unrelated_expenses(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        day = CalendarDate(date(2026, 9, 1))
        equal = SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)})
        lunch = AddExpense(ExpenseId("lunch"), day, NonNegativeCents(400), maya, equal)
        home = home.with_change(lunch, by=maya, recorded_at=RECORDED_AT)
        rent = DefineSplit(SplitId("rent"), DefinitionId("september"), day, equal)
        bill = AddExpense(ExpenseId("rent"), day, NonNegativeCents(100_000), maya, rent.split_id)
        edits = (
            rent,
            bill,
            EditExpense(bill.expense_id, NonNegativeCents(90_000)),
            EditSplitDefinition(
                rent.split_id, rent.definition_id, SplitWeights({jo: ShareWeight(1)})
            ),
            RecordPayment(PaymentId("rent"), day, jo, maya, PositiveCents(90_000)),
        )
        with patch.object(
            AddExpense, "resolve_split", autospec=True, side_effect=AddExpense.resolve_split
        ) as resolve:
            for edit in edits:
                home = home.with_change(edit, by=jo, recorded_at=RECORDED_AT)
        resolved = [call.args[0].expense_id for call in resolve.call_args_list]
        self.assertNotIn(lunch.expense_id, resolved)

    def test_contribution_inputs_cannot_change_a_bill_or_its_edit_history(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        amounts = {maya: SignedCents(80), jo: SignedCents(20)}
        bill = AddExpense(
            ExpenseId("coffee"),
            CalendarDate(date(2026, 9, 1)),
            NonNegativeCents(100),
            amounts,
            split=SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)}),
        )
        original = home.with_change(bill, by=jo, recorded_at=RECORDED_AT)
        amounts[maya] = SignedCents(-10)
        correction = EditExpense(bill.expense_id, NonNegativeCents(10), amounts)
        corrected = original.with_change(correction, by=maya, recorded_at=RECORDED_AT)
        amounts.clear()

        self.assertEqual(original.expenses[0].contributions, {maya: 80, jo: 20})
        self.assertEqual(corrected.expenses[0].contributions_cents, {maya: -10, jo: 20})
        self.assertEqual(corrected.expenses[0].date, bill.date)
        self.assertEqual(corrected.expenses[0].split, bill.split)
        self.assertEqual(
            corrected.history, (*original.history, Edit(maya, correction, RECORDED_AT))
        )
        self.assertEqual(correction.contributions, {maya: -10, jo: 20})
        self.assertEqual(explore(corrected).expenses[bill.expense_id].split, bill.split)

    def test_moving_onto_another_expenses_date_preserves_addition_order(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        friday = CalendarDate(date(2026, 10, 2))
        saturday = CalendarDate(date(2026, 10, 3))
        equal = SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)})
        first = AddExpense(ExpenseId("train"), saturday, NonNegativeCents(800), maya, equal)
        second = AddExpense(ExpenseId("lunch"), friday, NonNegativeCents(500), jo, equal)
        for bill in (first, second):
            home = home.with_change(bill, by=maya, recorded_at=RECORDED_AT)

        move = EditExpense(first.expense_id, date=friday)
        revised = home.with_change(move, by=jo, recorded_at=RECORDED_AT)

        self.assertEqual(revised.expenses, (dataclasses.replace(first, date=friday), second))
        self.assertEqual(revised.history, (*home.history, Edit(jo, move, RECORDED_AT)))
        self.assertEqual(home.expenses, (first, second))
        self.assertEqual(home.expenses[0].date, saturday)

    def test_move_checks_explicit_contributions_against_the_saved_cost(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        day = CalendarDate(date(2026, 9, 1))
        split = SplitWeights({jo: ShareWeight(1)})
        bill = AddExpense(ExpenseId("coffee"), day, NonNegativeCents(500), maya, split)
        home = home.with_change(bill, by=maya, recorded_at=RECORDED_AT)
        tomorrow = CalendarDate(date(2026, 9, 2))
        amounts = {jo: SignedCents(499)}
        move = EditExpense(bill.expense_id, contributions=amounts, date=tomorrow)
        amounts[jo] = SignedCents(500)
        with self.assertRaisesRegex(RuleViolation, "Contributions total 499 cents"):
            home.with_change(move, by=jo, recorded_at=RECORDED_AT)

        corrected = EditExpense(bill.expense_id, contributions=amounts, date=tomorrow)
        revised = home.with_change(corrected, by=jo, recorded_at=RECORDED_AT)
        self.assertEqual(revised.expenses[0].contributions_cents, {jo: 500})
        self.assertEqual(revised.expenses[0].date, tomorrow)

    def test_charge_correction_keeps_the_named_split_for_the_expense_date(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        rent = SplitId("rent")
        september = CalendarDate(date(2026, 9, 1))
        october = CalendarDate(date(2026, 10, 1))
        equal = SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)})
        first = DefineSplit(rent, DefinitionId("september"), september, equal)
        solo = SplitWeights({jo: ShareWeight(1)})
        later = DefineSplit(rent, DefinitionId("october"), october, solo)
        expense = AddExpense(
            ExpenseId("rent-september"), september, NonNegativeCents(100), maya, split=rent
        )
        for entry in (first, expense, later):
            home = home.with_change(entry, by=maya, recorded_at=RECORDED_AT)

        correction = EditExpense(expense.expense_id, NonNegativeCents(200))
        corrected = home.with_change(correction, by=maya, recorded_at=RECORDED_AT)

        self.assertEqual(corrected.expenses[0].split, rent)
        breakdown = explore(corrected).expenses[expense.expense_id]
        self.assertEqual(breakdown.split, first)
        self.assertEqual(breakdown.shares_cents, {maya: 100, jo: 100})

    def test_charge_correction_requires_an_existing_bill(self) -> None:
        home = Circle.create("Home", {jo: "Jo"})
        correction = EditExpense(ExpenseId("parking"), NonNegativeCents(100))
        with self.assertRaisesRegex(RuleViolation, "Expense 'parking' does not exist"):
            home.with_change(correction, by=jo, recorded_at=RECORDED_AT)

    def test_reapplying_a_bill_reproduces_the_snapshot_and_preserves_amount_types(self) -> None:
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        day = CalendarDate(date(2026, 9, 1))
        advance = RecordPayment(PaymentId("advance"), day, jo, maya, PositiveCents(100))
        paid = home.with_change(advance, by=jo, recorded_at=RECORDED_AT)
        bill = AddExpense(
            ExpenseId("lunch"),
            day,
            NonNegativeCents(400),
            maya,
            split=SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)}),
        )

        updated = paid.with_change(bill, by=maya, recorded_at=RECORDED_AT)
        self.assertEqual(updated, paid.with_change(bill, by=maya, recorded_at=RECORDED_AT))
        self.assertEqual(updated.history, (*paid.history, Edit(maya, bill, RECORDED_AT)))
        self.assertEqual(updated.payments, paid.payments)
        self.assertIsInstance(updated.payments[0].amount_cents, PositiveCents)
        (suggestion,) = explore(updated).suggested_payments
        self.assertEqual(suggestion, SuggestedPayment(jo, maya, PositiveCents(100)))
        self.assertIsInstance(suggestion.amount_cents, PositiveCents)
