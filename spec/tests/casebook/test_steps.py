"""One attempt can carry shared checks and a scenario-specific perspective."""

import pytest

from casebook import (
    GroupedSteps,
    Steps,
    day,
    dollars,
    expect,
    group,
    in_group,
    instant,
    scenario,
    step,
)
from casebook.execution import run
from casebook.results import CheckResult, Rejected

from .home_and_studio import home_utilities_due, jo, pay_utilities, utilities_payment


@step
def pay_bill() -> Steps:
    yield pay_utilities
    yield expect(utilities_payment.has_amount(dollars(40)), jo.is_settled())


@step
def settle_bill() -> Steps:
    yield pay_bill()
    yield expect(group.everyone_is_settled())


def test_delegation_preserves_order_scope_and_independent_annotations() -> None:
    payment = settle_bill()
    left, right = in_group("left"), in_group("right")

    @scenario(id="steps.scoped", start={"left": home_utilities_due, "right": home_utilities_due})
    def story() -> GroupedSteps:
        """The same payment settles each Circle independently."""
        yield left(payment.with_note("Jo pays.").focus_on(jo))
        yield right(payment)

    result = run(story)
    assert result.passed and run(story) == result
    trace = [s for s in result.steps if s.location.phase == "scenario"]
    assert [s.location.number for s in trace] == list(range(1, 9))
    assert [s.location.group_key for s in trace] == ["left"] * 4 + ["right"] * 4
    assert [s.step for s in trace] == [
        pay_utilities,
        utilities_payment.has_amount(dollars(40)),
        jo.is_settled(),
        group.everyone_is_settled(),
    ] * 2
    first, second = (s for s in result.attempts if s.location.phase == "scenario")
    assert result.focus is first is trace[0]
    assert first.commentary == "Jo pays."
    assert second is trace[4] and second.commentary is None and second.focus_member is None
    for check in trace[1:4] + trace[5:]:
        assert isinstance(check, CheckResult)
        assert check.before is check.after
    at_focus = result.at_focus()
    assert at_focus["left"] is trace[0].after
    assert at_focus["right"] is trace[4].before
    assert at_focus["right"] != result.final["right"]
    assert result.final["left"] == result.final["right"]


def test_first_failed_comparison_stops_the_group_the_step_and_the_story() -> None:
    @step
    def wrong_amount() -> Steps:
        yield pay_utilities
        yield expect(jo.is_settled(), utilities_payment.has_amount(dollars(39)), group.suggests())

    @step
    def finish() -> Steps:
        yield wrong_amount()
        yield expect(group.everyone_is_settled())

    @scenario(id="steps.failed", start=home_utilities_due)
    def story() -> Steps:
        """The second check fails."""
        yield finish().focus_on(jo)
        pytest.fail("The runner resumed the scenario after a failed check.")

    result = run(story)
    assert not result.passed
    assert result.steps[-1].location.number == 3
    assert result.steps[-1].step == utilities_payment.has_amount(dollars(39))
    assert result.focus is result.steps[-3]


def test_an_expected_rejection_is_one_attempt_with_an_unchanged_ledger() -> None:
    invalid = jo.pays(jo, dollars(40), on=day("2026-09-12"), id="self").recorded_by(
        jo, at=instant("2026-09-12 12:00Z")
    )

    @step
    def try_self_payment() -> Steps:
        yield expect(group.rejects(invalid, because="A payment needs two distinct members."))
        yield expect(group.has_edit_count(2), jo.owes(dollars(40)))

    @scenario(id="steps.rejected", start=home_utilities_due)
    def story() -> Steps:
        """Jo cannot pay herself."""
        yield try_self_payment().focus_on(jo).with_note("Jo still owes Maya.")

    result = run(story)
    assert result.passed and result.focus is not None
    assert isinstance(result.focus.observation, Rejected)
    assert result.focus.commentary == "Jo still owes Maya."
    assert result.focus.before == result.focus.after == result.final[None]
    assert result.at_focus()[None] is result.focus.before


def test_a_failure_before_the_focus_has_no_focus_snapshot() -> None:
    @scenario(id="steps.stopped", start=home_utilities_due)
    def story() -> Steps:
        """Jo still owes the payment when the first check runs."""
        yield expect(jo.is_settled())
        yield pay_bill().focus_on(jo)

    result = run(story)
    assert not result.passed and result.focus is None
    with pytest.raises(ValueError, match="steps.stopped did not reach a focus"):
        result.at_focus()


def test_a_step_requires_exactly_one_unscoped_attempt_before_any_checks() -> None:
    @step
    def empty() -> Steps:
        yield from ()

    @step
    def check_first() -> Steps:
        yield expect(jo.is_settled())
        yield pay_utilities

    @step
    def two_actions() -> Steps:
        yield pay_bill()
        yield pay_utilities

    @step
    def scoped() -> Steps:
        yield in_group("home")(pay_utilities)  # ty: ignore[invalid-yield]

    for invalid in (empty, check_first, scoped):
        with pytest.raises(TypeError, match="must start with one unscoped action"):
            invalid()
    with pytest.raises(TypeError, match="only checks after"):
        two_actions()


def test_annotations_cannot_silently_overwrite_an_inner_step() -> None:
    @step
    def already_annotated() -> Steps:
        yield pay_bill().focus_on(jo, note="Paid in full.")

    with pytest.raises(ValueError, match="only one focus"):
        already_annotated().focus_on(jo)
    with pytest.raises(ValueError, match="already has a note"):
        already_annotated().with_note("Another note.")


def test_expected_rejection_cannot_silently_discard_trailing_checks() -> None:
    rejection = group.rejects(pay_utilities, because="An expected rule message.")
    with pytest.raises(TypeError, match="on its own"):
        expect(rejection, jo.is_settled())  # ty: ignore[invalid-argument-type]
