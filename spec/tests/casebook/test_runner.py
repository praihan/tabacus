"""Regression tests for the Casebook runner."""

from typing import assert_type
from unittest.mock import patch

import pytest

import tabacus_rules as rules
from casebook import (
    Expectations,
    Fixture,
    GroupedSteps,
    PaymentKind,
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    payment,
    scenario,
)
from casebook.declaration.expectations import PaymentRecorder, PaymentRecording
from casebook.execution import run
from casebook.reporting import render_failure, render_trace
from casebook.results import (
    Accepted,
    AttemptResult,
    Checked,
    CheckResult,
    Missing,
    Recording,
    Rejected,
)

from .home_and_studio import (
    home_utilities_due,
    home_utilities_settled,
    jo,
    maya,
    pay_utilities,
    utilities_payment,
)


def test_only_requested_ledger_states_are_calculated_and_each_is_cached() -> None:
    bill = expense("electricity")

    @scenario(id="test.deferred_snapshots", start=home_utilities_due)
    def story() -> Steps:
        """Jo settles the bill before Maya corrects it from $80 to $90."""
        yield pay_utilities.focus_on(jo)
        yield bill.correct(dollars(90)).recorded_by(maya, at=instant("2026-09-13 12:00Z"))

    with patch.object(rules, "explore", wraps=rules.explore) as explore:

        def calculated_history_lengths() -> list[int]:
            return [len(call.args[0].history) for call in explore.call_args_list]

        result = run(story)
        assert result.passed and all(attempt.committed for attempt in result.attempts)
        assert not any(calculated_history_lengths())

        explore.reset_mock()
        assert "[Home] step 1" in render_trace(result)
        explore.assert_not_called()

        assert result.final[None].balances[jo] == dollars(-5)
        assert calculated_history_lengths() == [len(result.attempts)]

        explore.reset_mock()
        assert result.focus is not None
        focused = result.at_focus()[None]
        assert focused.balances[jo] == cents(0)
        assert calculated_history_lengths() == [len(focused.history)]

        original = result.recorded_step(bill).after
        assert original.expenses[bill.id].cost == dollars(80)

        explore.reset_mock()
        assert result.focus.before is original
        assert result.focus.after is focused
        assert result.attempts[-1].after is result.final[None]
        explore.assert_not_called()


def test_annotations_stay_on_executed_actions_and_out_of_the_ledger() -> None:
    @scenario(id="test.annotated", start=home_utilities_due)
    def annotated() -> Steps:
        """Jo pays the agreed amount."""
        yield expect(jo.owes(dollars(40)))
        yield pay_utilities.focus_on(jo, note="The payment clears Jo’s share.")
        yield expect(jo.is_settled())

    result = run(annotated)
    assert result.passed
    assert result.focus is result.steps[-2]
    assert result.focus is not None and result.focus.focus_member == jo
    assert result.focus.commentary == "The payment clears Jo’s share."
    assert result.focus.step == pay_utilities
    assert result.focus.committed
    assert isinstance(result.focus.observation, Accepted)
    assert result.focus.edit is result.focus.observation.edit
    assert result.focus.location.number == 2
    assert result.final == run(home_utilities_settled).final


def test_recorded_step_distinguishes_a_payment_from_a_corrected_fixture_expense() -> None:
    bill = expense("electricity")
    reimbursement = payment("electricity")
    date = day("2026-09-12")
    noon = instant("2026-09-12 12:00Z")

    @scenario(id="test.recorded_step", start=home_utilities_due)
    def story() -> Steps:
        """The expense and payment share an ID. Only the expense is corrected."""
        yield jo.pays(maya, dollars(40), on=date, id=reimbursement.id).recorded_by(jo, at=noon)
        yield bill.correct(dollars(90)).recorded_by(maya, at=noon)

    result = run(story)
    assert result.passed
    original = result.recorded_step(bill)
    assert original is result.attempts[1] and original.location.phase == "fixture"
    assert original.after.expenses[bill.id].cost == dollars(80)
    assert result.final[None].expenses[bill.id].cost == dollars(90)
    assert result.recorded_step(reimbursement) is result.attempts[2]


def test_commentary_alone_keeps_an_ordinary_replay_unfocused() -> None:
    @scenario(id="test.notes", start=home_utilities_due)
    def notes() -> Steps:
        """An explanatory note carries no verdict."""
        yield pay_utilities.with_note("Jo sends her share.")

    result = run(notes)
    assert result.passed and result.focus is None
    assert result.attempts[-1].commentary == "Jo sends her share."
    with pytest.raises(ValueError, match="nonempty"):
        pay_utilities.with_note("   ")


def test_only_one_focus_across_all_circles() -> None:
    starts = {"home": home_utilities_due, "studio": home_utilities_due}

    @scenario(id="test.two_focuses", start=starts)
    def two() -> GroupedSteps:
        """Both actions are in scope, but only one can open the story."""
        yield in_group("home")(pay_utilities.focus_on(jo))
        yield in_group("studio")(pay_utilities.focus_on(jo))

    with pytest.raises(ValueError, match="only one focus"):
        run(two)


def test_focus_member_must_belong_to_selected_circle() -> None:
    guest = member("Guest", id=99)

    @scenario(id="test.outsider", start=home_utilities_due)
    def outsider() -> Steps:
        """The member being shown must belong to the Circle."""
        yield pay_utilities.focus_on(guest)

    with pytest.raises(ValueError, match="Guest does not belong"):
        run(outsider)


@pytest.mark.parametrize("story_id", ["", "   "])
def test_scenario_requires_an_id_at_declaration(story_id: str) -> None:
    def story() -> Steps:
        """Check the electricity balance."""
        yield expect(jo.owes(dollars(40)))

    with pytest.raises(ValueError, match="nonempty scenario ID"):
        scenario(id=story_id, start=home_utilities_due)(story)


def test_generator_scenario_keeps_its_metadata_and_starts_fresh_each_run() -> None:
    starts = []

    @scenario(id="test.pay_utilities_share", start=home_utilities_due)
    def pay_utilities_share() -> Steps:
        """Jo pays her share.

        Jo starts with $40 due.

        Her payment settles her balance.
        """
        starts.append("started")
        yield expect(jo.owes(dollars(40)))
        yield pay_utilities
        yield expect(jo.is_settled())

    assert pay_utilities_share.title == "Jo pays her share."
    assert (
        pay_utilities_share.description
        == "Jo starts with $40 due.\n\nHer payment settles her balance."
    )
    assert starts == []
    first = run(pay_utilities_share)
    assert first.passed and first == run(pay_utilities_share)
    assert first.title == pay_utilities_share.title
    assert first.description == pay_utilities_share.description
    settled = run(home_utilities_settled)
    assert settled.description is None
    assert first.final == settled.final
    assert starts == ["started", "started"]


def test_generator_stops_at_the_first_failed_expectation() -> None:
    @scenario(id="test.stop_here", start=home_utilities_due)
    def stop_here() -> Steps:
        """Stop while Jo still owes for electricity."""
        yield expect(jo.is_settled())
        pytest.fail("The runner advanced past the failed expectation.")

    result = run(stop_here)
    assert stop_here.description is None and result.description is None
    last = result.steps[-1]
    assert not result.passed and last.location.number == 1
    assert isinstance(last, CheckResult)
    assert last.before is last.after
    assert last.expected == cents(0)
    assert last.actual == dollars(-40)
    assert "Jo owes $40.00" in render_failure(result)


def test_an_unexpected_rule_violation_is_a_failed_step() -> None:
    @scenario(id="test.invalid_payment", start=home_utilities_due)
    def invalid_payment() -> Steps:
        """Jo cannot pay herself."""
        yield expect(jo.owes(dollars(40)))
        yield jo.pays(jo, cents(1), on=day("2026-10-01"), id="self").recorded_by(
            jo, at=instant("2026-10-01 17:00Z")
        )

    result = run(invalid_payment)
    failure = result.steps[-1]
    assert not result.passed and failure.location.number == 2
    assert isinstance(failure, AttemptResult)
    assert failure.observation == Rejected("A payment needs two distinct members.")
    assert not failure.committed
    assert failure.edit is failure.step
    assert failure.before == failure.after


def test_empty_history_and_empty_suggestions_keep_their_declared_checks() -> None:
    history = group.has_history()
    suggestions = group.suggests()

    @scenario(id="test.empty", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """A new Circle has no edits or suggested payments."""
        yield expect(history, suggestions)

    result = run(story)
    expected: list[Checked] = [(history, (), ()), (suggestions, (), ())]
    assert result.passed
    assert [step.checked for step in result.steps if isinstance(step, CheckResult)] == expected


def test_each_recorder_check_produces_one_comparison() -> None:
    at = instant("2026-09-12 05:00-07:00")
    recorder = utilities_payment.was_recorded_by(jo)
    recording = utilities_payment.was_recorded_by(jo, at=at)
    assert_type(recorder, PaymentRecorder)
    assert_type(utilities_payment.was_recorded_by(jo, at=None), PaymentRecorder)
    assert_type(recording, PaymentRecording)

    @scenario(id="test.recording", start=home_utilities_settled)
    def story() -> Steps:
        """Check who recorded the payment, then check who and when together."""
        yield expect(recorder, recording)

    result = run(story)
    assert result.passed
    expected = Recording(jo, at)
    assert [step.checked for step in result.steps if isinstance(step, CheckResult)] == [
        (recorder, jo, jo),
        (recording, expected, expected),
    ]


@pytest.mark.parametrize(
    ("start", "check", "actual"),
    [
        (
            home_utilities_due,
            expect(utilities_payment.has_applied_amount(dollars(40))),
            Missing(utilities_payment.id),
        ),
        (
            home_utilities_settled,
            expect(utilities_payment.has_applied_amount(dollars(39))),
            dollars(40),
        ),
        (home_utilities_due, expect(utilities_payment.has_note(None)), Missing("utilities")),
        (home_utilities_settled, expect(utilities_payment.has_note("cash")), None),
        (
            home_utilities_due,
            expect(utilities_payment.has_kind(PaymentKind.ORDINARY)),
            Missing("utilities"),
        ),
        (
            home_utilities_settled,
            expect(utilities_payment.has_kind(PaymentKind.FORGIVENESS)),
            PaymentKind.ORDINARY,
        ),
        (home_utilities_settled, expect(group.has_payment_count(0)), 1),
        (home_utilities_settled, expect(group.has_payment_total(dollars(0))), dollars(40)),
        (
            home_utilities_due,
            expect(group.has_payment_count(0, recorded_after=utilities_payment)),
            Missing("utilities"),
        ),
        (
            home_utilities_settled,
            expect(group.has_payment_total(cents(0), recorded_after=payment("electricity"))),
            Missing("electricity"),
        ),
        (
            home_utilities_settled,
            expect(group.has_payment_count(0, sender=member("Sam", id=9))),
            Missing("Sam"),
        ),
        (
            home_utilities_due,
            expect(group.has_payment_total(cents(0), recipient=member("Sam", id=9))),
            Missing("Sam"),
        ),
        (
            home_utilities_settled,
            expect(utilities_payment.is_dated(day("2026-09-13"))),
            day("2026-09-12"),
        ),
        (home_utilities_due, expect(utilities_payment.was_recorded_by(jo)), Missing("utilities")),
        (
            home_utilities_due,
            expect(utilities_payment.was_recorded_by(jo, at=instant("2026-09-12 12:00Z"))),
            Missing("utilities"),
        ),
        (home_utilities_settled, expect(utilities_payment.was_recorded_by(maya)), jo),
        (
            home_utilities_settled,
            expect(utilities_payment.was_recorded_by(jo, at=instant("2026-09-12 11:59Z"))),
            Recording(jo, instant("2026-09-12 05:00-07:00")),
        ),
    ],
)
def test_payment_observations_report_actual_values(
    start: Fixture, check: Expectations, actual: object
) -> None:
    @scenario(id="test.payment", start=start)
    def story() -> Steps:
        """Read the payment in this fixture."""
        yield check

    result = run(story)
    failed = result.steps[-1]
    assert not result.passed and isinstance(failed, CheckResult)
    assert failed.actual == actual


def test_payment_filters_follow_acceptance_order_and_preserve_gross_amounts() -> None:
    @scenario(id="test.refund", start=home_utilities_settled)
    def refund() -> Steps:
        """Jo paid $40 in setup. A return and a second payment are entered out of date order."""
        yield expect(
            group.has_payment_count(1),
            group.has_payment_count(0, recorded_after=utilities_payment),
            group.has_payment_total(cents(0), recorded_after=utilities_payment),
        )
        yield maya.pays(jo, dollars(40), on=day("2026-09-15"), id="return").recorded_by(
            jo, at=instant("2026-09-16 10:00Z")
        )
        yield jo.pays(maya, cents(101), on=day("2026-09-11"), id="early").recorded_by(
            maya, at=instant("2026-09-16 11:00Z")
        )
        yield expect(
            group.has_payment_count(3),
            group.has_payment_total(cents(8101)),
            group.has_payment_count(2, sender=jo),
            group.has_payment_total(cents(4101), recipient=maya),
            group.has_payment_count(1, sender=maya, recipient=jo, recorded_after=utilities_payment),
            group.has_payment_total(
                dollars(40), sender=maya, recipient=jo, recorded_after=utilities_payment
            ),
            group.has_payment_count(1, sender=jo, recorded_after=utilities_payment),
            group.has_payment_total(cents(101), recorded_after=payment("return")),
            group.has_payment_count(0, recorded_after=payment("early")),
        )

    result = run(refund)
    assert result.passed, render_failure(result)
    assert result.steps[-1].before is result.steps[-1].after
    payments = result.final[None].payments
    assert tuple(payments) == ("utilities", "return", "early")
    assert payments["early"].recording == Recording(maya, instant("2026-09-16 11:00Z"))


def test_payment_checks_ignore_expenses_suggestions_rejections_and_other_circles() -> None:
    @scenario(
        id="test.count_local", start={"home": home_utilities_settled, "studio": home_utilities_due}
    )
    def story() -> GroupedSteps:
        """Only Home has an accepted payment."""
        studio = in_group("studio")
        trial = jo.pays(jo, dollars(40), on=day("2026-09-11"), id="trial").recorded_by(
            jo, at=instant("2026-09-11 14:00Z")
        )
        yield studio(trial.expect_rejection(because="A payment needs two distinct members."))
        yield studio(expect(group.has_payment_count(0), group.has_payment_total(cents(0))))
        yield in_group("home")(
            expect(group.has_payment_count(1), group.has_payment_total(dollars(40)))
        )
        yield studio(expect(group.has_payment_count(0, recorded_after=utilities_payment)))

    result = run(story)
    failed = result.steps[-1]
    assert not result.passed and isinstance(failed, CheckResult)
    assert failed.expected == 0
    assert failed.actual == Missing("utilities")
    assert result.recorded_step(utilities_payment).location.group_key == "home"
    with pytest.raises(ValueError, match="did not record.*utilities.*studio"):
        result.recorded_step(utilities_payment, group="studio")
    with pytest.raises(ValueError, match="did not record.*trial"):
        result.recorded_step(payment("trial"))


@pytest.mark.parametrize(
    ("check", "actual"),
    [
        (expect(payment("typo").is_deleted()), Missing("typo")),
        (expect(expense("utilities").is_deleted()), Missing("utilities")),
        (expect(expense("electricity").is_deleted()), False),
        (
            expect(group.has_payment_count(0, recorded_after=utilities_payment)),
            Missing("utilities"),
        ),
        (expect(utilities_payment.has_note(None)), Missing("utilities")),
    ],
)
def test_deletion_distinguishes_a_removed_payment_from_a_missing_or_live_entry(
    check: Expectations, actual: object
) -> None:
    @scenario(id="test.deleted", start=home_utilities_settled)
    def story() -> Steps:
        """The payment is gone. The electricity bill and original receipt remain."""
        yield utilities_payment.delete().recorded_by(maya, at=instant("2026-09-13 12:00Z"))
        yield expect(utilities_payment.is_deleted())
        yield check

    result = run(story)
    failure = result.steps[-1]
    assert not result.passed and isinstance(failure, CheckResult)
    assert failure.step in check.checks
    assert failure.actual == actual
    original = result.recorded_step(utilities_payment)
    assert original.after.payments["utilities"].amount == dollars(40)


def test_payment_failure_explains_filters_count_and_money() -> None:
    @scenario(id="test.payment_trace", start=home_utilities_settled)
    def story() -> Steps:
        """The recorded payment is excluded from both checks."""
        yield expect(
            group.has_payment_count(0, sender=jo, recipient=maya, recorded_after=utilities_payment),
            group.has_payment_total(cents(1), sender=jo, recorded_after=utilities_payment),
        )

    trace = render_failure(run(story))
    assert "Payment count from Jo to Maya recorded after 'utilities': 0" in trace
    assert (
        "Gross payment total from Jo recorded after 'utilities': expected $0.01, found $0.00."
        in trace
    )


def test_counts_require_nonnegative_whole_numbers() -> None:
    for count in (group.has_edit_count, group.has_payment_count):
        for value in (True, False):
            with pytest.raises(TypeError, match="whole number"):
                count(value)
        with pytest.raises(ValueError, match="negative"):
            count(-1)
        assert count(0).count == 0


def test_payment_totals_cannot_be_negative() -> None:
    with pytest.raises(ValueError, match="negative"):
        group.has_payment_total(cents(-1))


@pytest.mark.parametrize("valid", [True, False], ids=["unexpected_acceptance", "wrong_reason"])
def test_failed_rejection_check_preserves_the_snapshot(valid: bool) -> None:
    action = jo.pays(
        maya if valid else jo, cents(1), on=day("2026-09-29"), id="payment"
    ).recorded_by(jo, at=instant("2026-10-01 17:00Z"))

    @scenario(id="test.rejection", start=home_utilities_due)
    def story() -> Steps:
        """Test a different outcome from the real one."""
        yield action.expect_rejection(because="A different rule.").expect(group.has_history())
        pytest.fail("The runner resumed the story after the rejection failed.")

    result = run(story)
    failure = result.steps[-1]
    assert not result.passed
    assert isinstance(failure, AttemptResult)
    assert not failure.passed
    assert not failure.committed
    assert failure.edit == action
    if isinstance(failure.observation, Accepted):
        assert failure.edit is failure.observation.edit
    else:
        assert failure.edit is action
    assert failure.before == failure.after == result.final[None]
    assert "payment" not in result.final[None].payments
    with pytest.raises(ValueError, match="did not record.*payment"):
        result.recorded_step(payment("payment"))
    assert failure.observation == (
        Accepted(action) if valid else Rejected("A payment needs two distinct members.")
    )
    assert "A different rule." in render_failure(result)


def test_a_fixture_failure_identifies_its_own_step_and_group() -> None:
    zero = jo.pays(maya, cents(0), on=day("2026-09-29"), id="zero").recorded_by(
        jo, at=instant("2026-10-01 17:00Z")
    )
    bad = Fixture("test.zero", "Invalid setup", home_utilities_due, (zero,))

    @scenario(id="test.setup_fails", start={"left": bad, "right": home_utilities_due})
    def story() -> GroupedSteps:
        """Stop before opening the story."""
        pytest.fail("The story started after setup failed.")
        yield from ()

    result = run(story)
    failure = result.steps[-1]
    assert not result.passed and failure.location.phase == "fixture"
    assert (failure.location.story_id, failure.location.number, failure.location.group_key) == (
        "test.zero",
        1,
        "left",
    )
    assert result.final["left"] is failure.before
    assert result.final["right"] is result.initial["right"]
    assert "fixture test.zero, step 1" in render_failure(result)
    with pytest.raises(ValueError, match="did not record.*zero"):
        result.recorded_step(payment("zero"))


def test_input_mappings_are_captured_before_execution() -> None:
    leo = member("Leo", id=3)
    payers = {jo: dollars(60), maya: dollars(20)}
    split = dict(equal_weights(maya, leo))
    shares = {maya: dollars(40), leo: dollars(40)}
    parking = expense("parking")
    charge = parking.costs(
        dollars(80), on=day("2026-09-12"), contributions=payers, split=split
    ).recorded_by(jo, at=instant("2026-09-12 18:00Z"))
    check = expect(parking.has_shares(shares))
    payers.clear()
    split.clear()
    shares.clear()

    @scenario(id="test.frozen", start=circle("Parking", members=(jo, maya, leo)))
    def story() -> Steps:
        """The original values travel with each declaration."""
        yield charge
        yield check

    result = run(story)
    assert result.passed
    assert result.final[None].expenses["parking"].contributions == {
        jo: dollars(60),
        maya: dollars(20),
    }


def test_python_errors_keep_their_traceback_and_location() -> None:
    @scenario(id="test.broken_author", start=home_utilities_due)
    def story() -> Steps:
        """Surface the actual Python error."""
        yield expect(jo.owes(dollars(40)))
        raise RuntimeError("broken helper")

    with pytest.raises(RuntimeError, match=r"(?s)broken helper.*test\.broken_author, step 2"):
        run(story)
