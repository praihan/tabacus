"""These scenarios exercise the Circle rules through the public Tabacus API.

- Each scenario records changes with `circle.with_change` and inspects the result
  with `explore`.
- The assertions cover bill shares, member balances, edit history,
  suggested payments, and rejected changes.
"""

import unittest
from datetime import UTC, date, datetime, timedelta, timezone

import rent_correction as example
from tabacus import (
    AddExpense,
    CalendarDate,
    Circle,
    DefineSplit,
    DefinitionId,
    Edit,
    EditSplitDefinition,
    ExpenseId,
    Instant,
    MemberId,
    NonNegativeCents,
    PaymentId,
    PositiveCents,
    RecordPayment,
    RuleViolation,
    ShareWeight,
    SplitId,
    SplitWeights,
    Transfer,
    explore,
)

RECORDED_AT = Instant(datetime(2026, 11, 3, 18, 15, tzinfo=UTC))


class CircleRules(unittest.TestCase):
    def test_new_circle_starts_with_its_members_and_no_entries(self) -> None:
        maya, jo = example.MAYA, example.JO
        members = {maya: "Maya", jo: "Jo"}
        home = Circle.create("Home", members)
        members.clear()

        self.assertEqual(home.name, "Home")
        self.assertEqual(home.members, {maya: "Maya", jo: "Jo"})
        self.assertEqual(home.definitions, ())
        self.assertEqual(home.expenses, ())
        self.assertEqual(home.payments, ())
        self.assertEqual(home.history, ())
        self.assertEqual(explore(home).balances_cents, {maya: 0, jo: 0})

    def test_factory_rejects_supplied_records_and_history(self) -> None:
        for field in ("definitions", "expenses", "payments", "history", "_ledger"):
            with self.subTest(field=field), self.assertRaises(TypeError):
                Circle.create("Home", {example.MAYA: "Maya"}, **{field: ()})

    def test_with_change_returns_a_new_snapshot_with_one_edit(self) -> None:
        maya, jo = example.MAYA, example.JO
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

    def test_equal_instants_keep_acceptance_order(self) -> None:
        maya, jo = example.MAYA, example.JO
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        day = CalendarDate(date(2026, 9, 1))
        first = RecordPayment(PaymentId("z"), day, jo, maya, PositiveCents(20))
        second = RecordPayment(PaymentId("a"), day, maya, jo, PositiveCents(10))
        home = home.with_change(first, by=jo, recorded_at=RECORDED_AT)
        home = home.with_change(second, by=maya, recorded_at=RECORDED_AT)
        self.assertEqual(
            home.history, (Edit(jo, first, RECORDED_AT), Edit(maya, second, RECORDED_AT))
        )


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
    def test_zero_cost_bill_assigns_zero_to_each_participant(self) -> None:
        maya, jo = example.MAYA, example.JO
        day = CalendarDate(date(2026, 9, 1))
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        terms = DefineSplit(
            example.RENT,
            example.SEPTEMBER,
            day,
            SplitWeights({maya: ShareWeight(3), jo: ShareWeight(2)}),
        )
        home = home.with_change(terms, by=maya, recorded_at=RECORDED_AT)
        zero = NonNegativeCents(0)
        self.assertIs(NonNegativeCents(zero), zero)
        bill = AddExpense(example.RENT_BILL, day, zero, maya, example.RENT)
        view = explore(home.with_change(bill, by=maya, recorded_at=RECORDED_AT))
        self.assertEqual(view.expenses[example.RENT_BILL].shares_cents, {maya: 0, jo: 0})
        self.assertEqual(view.balances_cents, {maya: 0, jo: 0})
        self.assertEqual(view.suggested_payments, ())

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
    def test_a_split_requires_at_least_one_participant(self) -> None:
        with self.assertRaises(RuleViolation):
            SplitWeights({})

    def test_weights_compare_and_hash_by_member_and_share_count(self) -> None:
        maya, jo = example.MAYA, example.JO
        original = {maya: ShareWeight(3), jo: ShareWeight(2)}
        weights = SplitWeights(original)
        reordered = SplitWeights({jo: ShareWeight(2), maya: ShareWeight(3)})
        original.clear()

        self.assertEqual(weights, {maya: ShareWeight(3), jo: ShareWeight(2)})
        self.assertEqual(weights, reordered)
        self.assertEqual(hash(weights), hash(reordered))
        self.assertEqual(weights[maya], ShareWeight(3))


class RentRules(unittest.TestCase):
    """The rent scenarios follow a split edit after both members have settled.

    - Jo's $400 payment still counts when her September share rises to $500,
      leaving $100 due. October's bill keeps its own terms.
    - A rejected edit preserves the settled snapshot and its history.
    - The Circle and its split definition retain the members and shares
      originally supplied. When equal shares leave one cent to assign,
      the lower member ID takes it.
    """

    def test_correcting_settled_rent_preserves_the_payment_and_reopens_the_balance(self) -> None:
        maya, jo = example.MAYA, example.JO
        settled, corrected = example.rent_correction()
        before, after = explore(settled), explore(corrected)

        self.assertEqual(
            before.expenses[example.RENT_BILL].shares_cents, {maya: 60_000, jo: 40_000}
        )
        self.assertEqual(before.balances_cents, {maya: 0, jo: 0})
        self.assertEqual(before.suggested_payments, ())
        self.assertIsInstance(settled.payments[0].amount_cents, PositiveCents)
        self.assertEqual(settled.payments[0].amount_cents, 40_000)
        self.assertEqual(corrected.payments, settled.payments)
        self.assertEqual(after.expenses[example.RENT_BILL].shares_cents, {maya: 50_000, jo: 50_000})
        self.assertEqual(after.balances_cents, {maya: 10_000, jo: -10_000})
        self.assertEqual(after.suggested_payments, (Transfer(jo, maya, PositiveCents(10_000)),))
        self.assertIsInstance(after.suggested_payments[0].amount_cents, PositiveCents)

    def test_rent_scenario_reproduces_complete_snapshots_and_history(self) -> None:
        settled, corrected = example.rent_correction()
        self.assertEqual((settled, corrected), example.rent_correction())
        self.assertEqual(settled.payments[0].date, CalendarDate(date(2026, 9, 29)))
        self.assertEqual(
            settled.history[-1].recorded_at, Instant(datetime(2026, 10, 1, 17, tzinfo=UTC))
        )
        self.assertEqual(corrected.history[-1].recorded_at, RECORDED_AT)

    def test_split_edit_stops_at_next_definition(self) -> None:
        maya, jo = example.MAYA, example.JO
        original, _ = example.rent_correction()
        october = DefinitionId("rent-october")
        home = original.with_change(
            DefineSplit(
                example.RENT,
                october,
                CalendarDate(date(2026, 10, 1)),
                SplitWeights({maya: ShareWeight(1), jo: ShareWeight(3)}),
            ),
            by=jo,
            recorded_at=RECORDED_AT,
        )
        bill = ExpenseId("october-rent")
        home = home.with_change(
            AddExpense(
                bill, CalendarDate(date(2026, 10, 1)), NonNegativeCents(100_000), maya, example.RENT
            ),
            by=maya,
            recorded_at=RECORDED_AT,
        )
        corrected = home.with_change(
            EditSplitDefinition(
                example.SEPTEMBER, SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)})
            ),
            by=maya,
            recorded_at=RECORDED_AT,
        )
        before, after = explore(home), explore(corrected)
        self.assertEqual(after.expenses[bill], before.expenses[bill])
        self.assertEqual(after.expenses[bill].shares_cents[jo], 75_000)
        self.assertEqual(after.balances_cents[jo] - before.balances_cents[jo], -10_000)

    def test_inputs_are_snapshotted_and_member_ids_break_rounding_ties(self) -> None:
        maya, jo = example.MAYA, example.JO
        members = {jo: "Jo", maya: "Maya"}
        weights = {jo: ShareWeight(1), maya: ShareWeight(1)}
        home = Circle.create("Home", members)
        definition = DefineSplit(
            example.RENT, example.SEPTEMBER, CalendarDate(date(2026, 9, 1)), SplitWeights(weights)
        )
        members.clear()
        weights[jo] = ShareWeight(99)
        home = home.with_change(definition, by=jo, recorded_at=RECORDED_AT)
        bill = AddExpense(
            example.RENT_BILL, CalendarDate(date(2026, 9, 1)), NonNegativeCents(1), jo, example.RENT
        )
        view = explore(home.with_change(bill, by=jo, recorded_at=RECORDED_AT))
        self.assertEqual(view.expenses[example.RENT_BILL].shares_cents, {maya: 1, jo: 0})
        self.assertEqual(view.balances_cents, {maya: -1, jo: 1})

    def test_rejected_edit_preserves_settled_snapshot(self) -> None:
        home, _ = example.rent_correction()
        change = EditSplitDefinition(
            example.SEPTEMBER, SplitWeights({MemberId(99): ShareWeight(1)})
        )
        with self.assertRaises(RuleViolation):
            home.with_change(change, by=example.MAYA, recorded_at=RECORDED_AT)
        self.assertEqual(len(home.history), 3)
        self.assertEqual(explore(home).suggested_payments, ())


class ExpenseRules(unittest.TestCase):
    """The bill scenarios cover dated splits and who pays for a purchase.

    - A May bill entered after a June bill still uses May's terms. A bill
      dated June 1 uses the definition that starts that day.
    - A member can pay the full bill even when only other members share
      its cost.
    """

    def test_bill_before_first_definition_identifies_bill_split_and_date(self) -> None:
        maya, jo = MemberId(1), MemberId(2)
        home = Circle.create("Home", {maya: "Maya", jo: "Jo"})
        rent = SplitId("Rent")
        terms = DefineSplit(
            rent,
            DefinitionId("september-rent"),
            CalendarDate(date(2026, 9, 1)),
            SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)}),
        )
        home = home.with_change(terms, by=maya, recorded_at=RECORDED_AT)
        bill_date = CalendarDate(date(2026, 8, 31))

        for bill_id in ("cabin-32", "cabin-33"):
            with self.subTest(bill_id=bill_id):
                bill = AddExpense(
                    ExpenseId(bill_id), bill_date, NonNegativeCents(10_000), maya, rent
                )
                with self.assertRaises(RuleViolation) as caught:
                    home.with_change(bill, by=maya, recorded_at=RECORDED_AT)
                self.assertEqual(
                    str(caught.exception),
                    f"Bill '{bill_id}' uses split 'Rent', which has no definition "
                    "on or before 2026-08-31.",
                )

    def test_backdated_bill_uses_the_definition_effective_on_its_bill_date(self) -> None:
        ana, ben = MemberId(1), MemberId(2)
        split = SplitId("studio")
        may, june = DefinitionId("may"), DefinitionId("june")
        may_bill, june_bill = ExpenseId("may-bill"), ExpenseId("june-bill")
        studio = Circle.create("Studio", {ana: "Ana", ben: "Ben"})
        studio = studio.with_change(
            DefineSplit(
                split,
                may,
                CalendarDate(date(2026, 5, 1)),
                SplitWeights({ana: ShareWeight(2), ben: ShareWeight(1)}),
            ),
            by=ana,
            recorded_at=RECORDED_AT,
        )
        studio = studio.with_change(
            DefineSplit(
                split,
                june,
                CalendarDate(date(2026, 6, 1)),
                SplitWeights({ana: ShareWeight(1), ben: ShareWeight(1)}),
            ),
            by=ana,
            recorded_at=RECORDED_AT,
        )
        studio = studio.with_change(
            AddExpense(
                june_bill, CalendarDate(date(2026, 6, 1)), NonNegativeCents(9_000), ana, split
            ),
            by=ana,
            recorded_at=RECORDED_AT,
        )
        studio = studio.with_change(
            AddExpense(
                may_bill, CalendarDate(date(2026, 5, 31)), NonNegativeCents(9_000), ana, split
            ),
            by=ana,
            recorded_at=RECORDED_AT,
        )

        bills = explore(studio).expenses
        self.assertEqual(bills[may_bill].definition_id, may)
        self.assertEqual(bills[may_bill].shares_cents, {ana: 6_000, ben: 3_000})
        self.assertEqual(bills[june_bill].definition_id, june)
        self.assertEqual(bills[june_bill].shares_cents, {ana: 4_500, ben: 4_500})

    def test_payer_can_cover_a_bill_entirely_for_other_members(self) -> None:
        ana, bo, lee = MemberId(2), MemberId(5), MemberId(9)
        day = CalendarDate(date(2026, 5, 1))
        split, bill = SplitId("paint"), ExpenseId("paint-bill")
        studio = Circle.create("Studio", {lee: "Lee", bo: "Bo", ana: "Ana"})
        studio = studio.with_change(
            DefineSplit(
                split,
                DefinitionId("may"),
                day,
                SplitWeights({bo: ShareWeight(1), ana: ShareWeight(1)}),
            ),
            by=bo,
            recorded_at=RECORDED_AT,
        )
        studio = studio.with_change(
            AddExpense(bill, day, NonNegativeCents(1_001), lee, split),
            by=lee,
            recorded_at=RECORDED_AT,
        )

        view = explore(studio)
        self.assertEqual(view.expenses[bill].shares_cents, {ana: 501, bo: 500})
        self.assertEqual(view.balances_cents, {ana: -501, bo: -500, lee: 1_001})


class PaymentRules(unittest.TestCase):
    """The payment scenarios follow money between members of one Circle.

    - A partial payment leaves an amount due. An exact payment settles
      the debt. An overpayment gives the sender a credit.
    - Any Circle member can record the transfer, and the history names
      the recorder. The Circle rejects entries from an outsider.
    - A payment in Garden affects only Garden, even when the same two
      people also belong to Kitchen.
    """

    def test_recorded_amount_can_partly_settle_fully_settle_or_reverse_a_debt(self) -> None:
        lin, ari, pat = MemberId(1), MemberId(2), MemberId(3)
        day = CalendarDate(date(2026, 5, 1))
        split = SplitId("ticket")
        club = Circle.create("Club", {lin: "Lin", ari: "Ari", pat: "Pat"})
        club = club.with_change(
            DefineSplit(split, DefinitionId("lin-only"), day, SplitWeights({lin: ShareWeight(1)})),
            by=lin,
            recorded_at=RECORDED_AT,
        )
        club = club.with_change(
            AddExpense(ExpenseId("ticket"), day, NonNegativeCents(1_800), ari, split),
            by=ari,
            recorded_at=RECORDED_AT,
        )

        for amount, lin_balance, plan in (
            (1_000, -800, (Transfer(lin, ari, PositiveCents(800)),)),
            (1_800, 0, ()),
            (2_000, 200, (Transfer(ari, lin, PositiveCents(200)),)),
        ):
            with self.subTest(recorded_cents=amount):
                payment = RecordPayment(
                    PaymentId("ticket-money"), day, lin, ari, PositiveCents(amount)
                )
                updated = club.with_change(payment, by=pat, recorded_at=RECORDED_AT)
                view = explore(updated)
                self.assertEqual(updated.history[-1], Edit(pat, payment, RECORDED_AT))
                self.assertEqual(view.balances_cents, {lin: lin_balance, ari: -lin_balance, pat: 0})
                self.assertEqual(view.suggested_payments, plan)

    def test_recorded_payment_requires_two_distinct_members(self) -> None:
        maya = example.MAYA
        with self.assertRaises(RuleViolation):
            RecordPayment(
                PaymentId("rent"), CalendarDate(date(2026, 9, 1)), maya, maya, PositiveCents(100)
            )

    def test_payment_only_affects_the_circle_where_it_was_recorded(self) -> None:
        sol, uma = MemberId(1), MemberId(2)
        members = {sol: "Sol", uma: "Uma"}
        garden, kitchen = Circle.create("Garden", members), Circle.create("Kitchen", members)
        advance = RecordPayment(
            PaymentId("seeds"), CalendarDate(date(2026, 5, 1)), sol, uma, PositiveCents(400)
        )
        with self.assertRaises(RuleViolation):
            garden.with_change(advance, by=MemberId(99), recorded_at=RECORDED_AT)
        updated = garden.with_change(advance, by=uma, recorded_at=RECORDED_AT)

        self.assertEqual(explore(updated).balances_cents, {sol: 400, uma: -400})
        self.assertEqual(explore(kitchen).balances_cents, {sol: 0, uma: 0})
        self.assertEqual(explore(garden).balances_cents, {sol: 0, uma: 0})
        self.assertEqual(garden.history, ())


class SettlementRules(unittest.TestCase):
    """The settlement scenarios cover the fewest-payments rule and its tie-breaker.

    - If one pairing takes two payments and another takes three, the
      Circle suggests the two-payment plan.
    - When both pairings take two payments, the member IDs determine
      which pairing the Circle suggests.
    """

    def test_a_transfer_requires_two_distinct_members(self) -> None:
        maya = example.MAYA
        with self.assertRaisesRegex(RuleViolation, "two distinct members"):
            Transfer(maya, maya, PositiveCents(100))

    def test_settlement_minimizes_transfers_before_breaking_ties_by_member_id(self) -> None:
        ana, bo, cy, dev = MemberId(1), MemberId(2), MemberId(3), MemberId(4)
        day = CalendarDate(date(2026, 5, 1))
        club = Circle.create("Club", {dev: "Dev", cy: "Cy", bo: "Bo", ana: "Ana"})
        club = club.with_change(
            RecordPayment(PaymentId("dev-advance"), day, dev, ana, PositiveCents(100)),
            by=dev,
            recorded_at=RECORDED_AT,
        )

        for advance, expected in (
            (200, (Transfer(ana, dev, PositiveCents(100)), Transfer(bo, cy, PositiveCents(200)))),
            (100, (Transfer(ana, cy, PositiveCents(100)), Transfer(bo, dev, PositiveCents(100)))),
        ):
            with self.subTest(cy_advance_cents=advance):
                payment = RecordPayment(
                    PaymentId("cy-advance"), day, cy, bo, PositiveCents(advance)
                )
                view = explore(club.with_change(payment, by=cy, recorded_at=RECORDED_AT))
                self.assertEqual(view.suggested_payments, expected)
