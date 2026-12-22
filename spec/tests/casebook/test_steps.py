"""One attempt can carry shared checks and a scenario-specific perspective."""

from typing import TYPE_CHECKING, get_type_hints

import pytest

from casebook import (
    ActionStep,
    GroupedSteps,
    Member,
    RecordedAction,
    Steps,
    day,
    dollars,
    expect,
    group,
    in_group,
    instant,
    scenario,
)
from casebook.declaration.expectations import BalanceEquals, Rejects
from casebook.execution import run
from casebook.results import CheckResult, Rejected

from .home_and_studio import home_utilities_due, jo, pay_utilities, utilities_payment


def pay_bill() -> ActionStep:
    return pay_utilities.expect(utilities_payment.has_applied_amount(dollars(40)), jo.is_settled())


def settle_bill() -> ActionStep:
    return pay_bill().expect(group.everyone_is_settled())


def test_expectation_types_resolve_at_runtime() -> None:
    assert get_type_hints(BalanceEquals)["member"] is Member
    assert get_type_hints(Rejects)["attempt"] is RecordedAction


def test_appending_checks_preserves_order_scope_and_independent_annotations() -> None:
    payment = settle_bill()
    left, right = in_group("left"), in_group("right")

    @scenario(id="steps.scoped", start={"left": home_utilities_due, "right": home_utilities_due})
    def story() -> GroupedSteps:
        """The same payment settles each Circle independently."""
        yield left(payment.with_commentary("Jo pays.").focus_on(jo))
        yield right(payment)

    result = run(story)
    assert result.passed and run(story) == result
    trace = [s for s in result.steps if s.location.phase == "scenario"]
    assert [s.location.number for s in trace] == list(range(1, 9))
    assert [s.location.group_key for s in trace] == ["left"] * 4 + ["right"] * 4
    assert [s.step for s in trace] == [
        pay_utilities,
        utilities_payment.has_applied_amount(dollars(40)),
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
    def wrong_amount() -> ActionStep:
        return pay_utilities.expect(
            jo.is_settled(),
            utilities_payment.has_applied_amount(dollars(39)),
            group.suggests_no_payments(),
        )

    @scenario(id="steps.failed", start=home_utilities_due)
    def story() -> Steps:
        """The second check fails."""
        yield wrong_amount().expect(group.everyone_is_settled()).focus_on(jo)
        pytest.fail("The runner resumed the scenario after a failed check.")

    result = run(story)
    assert not result.passed
    assert result.steps[-1].location.number == 3
    assert result.steps[-1].step == utilities_payment.has_applied_amount(dollars(39))
    assert result.focus is result.steps[-3]


def test_an_expected_rejection_is_one_attempt_with_an_unchanged_ledger() -> None:
    invalid = jo.pays(jo, dollars(40), on=day("2026-09-12"), id="self").recorded_by(
        jo, at=instant("2026-09-12 12:00Z")
    )

    refusal = invalid.expect_rejection(because="A payment needs two distinct members.")

    @scenario(id="steps.rejected", start=home_utilities_due)
    def story() -> Steps:
        """Jo cannot pay herself."""
        yield refusal.focus_on(jo, commentary="Jo still owes Maya.").expect(
            group.has_edit_count(2), jo.owes(dollars(40))
        )

    result = run(story)
    assert result.passed and result.focus is not None
    assert isinstance(result.focus.observation, Rejected)
    assert result.focus.passed and not result.focus.committed
    assert result.focus.edit is invalid
    assert result.focus.commentary == "Jo still owes Maya."
    assert [s.step for s in result.steps[-2:]] == [group.has_edit_count(2), jo.owes(dollars(40))]
    assert refusal.checks == () and refusal.focus_member is None and refusal.commentary is None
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


def test_expect_requires_checks_on_one_unscoped_attempt() -> None:
    step = pay_bill()
    with pytest.raises(TypeError):
        pay_utilities.expect()  # ty: ignore[missing-argument]
    with pytest.raises(TypeError):
        step.expect()  # ty: ignore[missing-argument]
    if TYPE_CHECKING:
        # The public signature rules out a second attempt or a separate Circle.
        pay_utilities.expect(pay_utilities)  # ty: ignore[invalid-argument-type]
        step.expect(jo.is_settled(), step)  # ty: ignore[invalid-argument-type]
        step.expect(in_group("home")(pay_utilities))  # ty: ignore[invalid-argument-type]
        expect(jo.is_settled()).expect(jo.is_settled())  # ty: ignore[missing-attribute]


def test_annotations_cannot_silently_overwrite_an_inner_step() -> None:
    annotated = (
        pay_bill().focus_on(jo, commentary="Paid in full.").expect(group.everyone_is_settled())
    )
    with pytest.raises(ValueError, match="only one focus"):
        annotated.focus_on(jo)
    with pytest.raises(ValueError, match="already has commentary"):
        annotated.with_commentary("Another explanation.")


@pytest.mark.parametrize("attached", [False, True], ids=["standalone", "attached"])
def test_an_attempt_in_a_check_position_is_an_authoring_error(attached: bool) -> None:
    nested = pay_utilities.expect(group.has_payment_count(999))

    @scenario(id="steps.nested", start=home_utilities_due)
    def story() -> Steps:
        """A misplaced payment must never execute as a check."""
        if attached:
            trial = pay_utilities.expect_rejection(because="Duplicate payment ID in this circle.")
            yield pay_utilities.expect(trial)  # ty: ignore[invalid-argument-type]
        else:
            yield expect(nested, jo.is_settled())  # ty: ignore[invalid-argument-type]

    number = 2 if attached else 1
    with pytest.raises(TypeError, match=rf"(?s)Expected a check.*steps.nested, step {number}"):
        run(story)
