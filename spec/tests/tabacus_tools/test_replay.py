"""Selection of accepted scenarios and differences between recorded executions."""

from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest

from casebook import (
    Member,
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
)
from casebook.declaration.actions import CorrectTerms
from casebook.declaration.expectations import Rejects
from casebook.execution import run
from casebook.results import CheckResult, Rejected, RunResult
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.payments.test_payment_corrections import case_wrong_recipient
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
    case_rejected_edit_preserves_settlement,
)
from tabacus_tools import replay

from .helpers import FixedSnapshot, unpaid_rent


def test_accepted_ids_remain_unique_across_files(inbox: Path) -> None:
    for name in ("test_first.py", "test_second.py"):
        (inbox.parent / name).write_text(
            "from scenarios.splits.test_corrections import case_correct_settled_rent\n",
            encoding="utf8",
        )
    with (
        patch.object(replay, "_SCENARIOS", inbox.parent),
        pytest.raises(ValueError, match="duplicate scenario"),
    ):
        replay.accepted()


def test_accepted_comparison_follows_requested_order() -> None:
    first, second = case_correction_stops_at_next_definition, case_correct_settled_rent
    assert replay.run_scenarios(first.id, second.id) == [run(first), run(second)]


def test_invalid_selection_fails_before_any_scenario_runs() -> None:
    known = case_correct_settled_rent.id
    with patch.object(replay, "run") as execute:
        with pytest.raises(ValueError, match="Unknown"):
            replay.run_scenarios(known, "unknown.id")
        with pytest.raises(ValueError, match="distinct"):
            replay.run_scenarios(known, known)
        execute.assert_not_called()


def test_replay_checks_names_even_on_rejected_nonmember_splits() -> None:
    result = run(case_rejected_edit_preserves_settlement)
    point = result.focus
    assert point is not None and isinstance(point.observation, Rejected)
    trial = point.step
    assert isinstance(trial, Rejects)
    edit = trial.attempt.action
    assert isinstance(edit, CorrectTerms)
    assert edit.weights is not None
    weights = frozendict(
        (member("Visitor", id=person.id) if person.id == 99 else person, weight)
        for person, weight in edit.weights.items()
    )
    attempt = replace(trial.attempt, action=replace(edit, weights=weights))
    changed = replace(point, step=replace(trial, attempt=attempt))
    second = replace(result, steps=tuple(changed if s is point else s for s in result.steps))
    assert result == second  # Member identity uses the ID.
    difference = replay.first_difference([result], [second])
    assert difference is not None
    assert "member 99" in difference and "Guest" in difference and "Visitor" in difference


def test_replay_checks_circle_order_and_names_the_changed_circle() -> None:
    result = run(case_two_receipts_named_paint)
    reversed_groups = frozendict(reversed(tuple(result.initial.items())))
    changed = replace(result, initial=reversed_groups)
    assert changed == result
    assert replay.first_difference([result], [changed]) == (
        f"{result.story_id} · initial Circle order changed."
    )
    point = next(s for s in result.attempts if s.location.phase == "scenario")
    location = point.location
    changed = replace(
        result,
        steps=tuple(replace(s, commentary="Changed") if s is point else s for s in result.steps),
    )
    difference = replay.first_difference([result], [changed])
    assert difference == (
        f"{result.story_id} · scenario step {location.number} in {location.group_key}"
        " — commentary changed."
    )


def _dinner(
    *,
    members: tuple[Member, ...] = (maya, jo),
    payers: tuple[Member, ...] = (maya, jo),
    expected: tuple[Member, ...] = (maya, jo),
) -> RunResult:
    """Vary one mapping at a time while keeping the dinner settled."""

    @scenario(id="dinner", start=circle("Home", members=members))
    def story() -> Steps:
        """Maya and Jo each pay their half of dinner."""
        dinner = expense("dinner").costs(
            dollars(4),
            on=day("2026-09-29"),
            contributions=dict.fromkeys(payers, dollars(2)),
            split=equal_weights(maya, jo),
        )
        yield dinner.recorded_by(maya, at=instant("2026-09-29 18:00Z"))
        yield expect(group.has_balances(dict.fromkeys(expected, dollars(0))))

    result = run(story)
    assert result.passed
    return result


def test_replay_distinguishes_reordered_members_from_different_members() -> None:
    first = _dinner()
    reordered = _dinner(members=(jo, maya))
    assert first == reordered
    assert replay.first_difference([first], [reordered]) == (
        "dinner · initial.balances key order changed."
    )

    expanded = (maya, jo, member("Lee", id=3))
    with_lee = _dinner(members=expanded, expected=expanded)
    assert replay.first_difference([first], [with_lee]) == "dinner · initial.balances keys changed."


def test_replay_checks_payer_order_even_when_contributions_match() -> None:
    first = _dinner()
    reordered = _dinner(payers=(jo, maya))
    assert first == reordered
    assert replay.first_difference([first], [reordered]) == (
        "dinner · scenario step 1 — step.action.contributions key order changed."
    )


def test_replay_checks_order_in_a_passing_expectation() -> None:
    first = _dinner()
    reordered = _dinner(expected=(jo, maya))
    assert first == reordered
    assert replay.first_difference([first], [reordered]) == (
        "dinner · scenario step 2 — step.amounts key order changed."
    )


def test_replay_compares_order_and_location_before_later_differences() -> None:
    first = run(case_correct_settled_rent)
    other = run(case_two_receipts_named_paint)
    assert replay.first_difference([first], [run(case_correct_settled_rent)]) is None
    assert replay.first_difference([first, other], [other, first]) == (
        f"Story 1 changed from {first.story_id} to {other.story_id}."
    )
    assert replay.first_difference([first], [first, other]) == (
        f"{other.story_id} appeared only on the second replay."
    )
    assert replay.first_difference([first, other], [first]) == (
        f"{other.story_id} was missing on the second replay."
    )
    assert replay.first_difference([first], [replace(first, description="New description")]) == (
        f"{first.story_id} · description changed."
    )
    shortened = replace(first, steps=first.steps[:-1])
    assert replay.first_difference([first], [shortened]) == (
        f"{first.story_id} · scenario step {first.steps[-1].location.number} "
        "appeared only on the first replay."
    )
    setup, *rest = first.steps
    changed = replace(first, steps=(replace(setup, commentary="New note"), *rest))
    assert replay.first_difference([first], [changed]) == (
        f"{first.story_id} · fixture {setup.location.story_id} step 1 — commentary changed."
    )


def test_replay_names_the_changed_value_in_a_check() -> None:
    first = run(unpaid_rent)
    *setup, check = first.steps
    assert isinstance(check, CheckResult)
    revised = replace(check, checked=(jo.is_settled(), dollars(0), dollars(-300)))
    second = replace(first, steps=(*setup, revised))
    assert replay.first_difference([first], [second]) == (
        f"{first.story_id} · scenario step 1 — observation.actual.cents changed."
    )


def test_replay_locates_a_check_replaced_by_an_attempt_after_setup() -> None:
    def pay_rent() -> Steps:
        yield jo.pays(maya, dollars(400), on=day("2026-09-29"), id="rent").recorded_by(
            jo, at=instant("2026-10-01 17:00Z")
        )

    first = run(unpaid_rent)
    second = run(replace(unpaid_rent, steps=pay_rent))
    assert replay.first_difference([first], [second]) == (
        f"{first.story_id} · scenario step 1 — step changed."
    )


def test_replay_distinguishes_an_unchanged_snapshot_from_a_copy() -> None:
    result = run(case_correct_settled_rent)
    *earlier, check = result.steps
    assert check.before is check.after
    copied = replace(check, before=replace(check.before))
    second = replace(result, steps=(*earlier, copied))
    assert result == second
    assert replay.first_difference([result], [second]) == (
        f"{result.story_id} · scenario step {check.location.number} "
        "— before references a different snapshot."
    )


def test_replay_ignores_how_snapshots_are_stored() -> None:
    result = _dinner()
    (dinner,) = result.attempts
    stored = replace(dinner, _after=FixedSnapshot(dinner.after))
    same = replace(result, steps=(stored, *result.steps[1:]))
    assert replay.first_difference([result], [same]) is None


def test_replay_detects_changed_balances_after_the_same_edit() -> None:
    result = _dinner()
    (dinner,) = result.attempts
    balances = frozendict({maya: dollars(1), jo: dollars(-1)})
    revised = replace(dinner, _after=FixedSnapshot(replace(dinner.after, balances=balances)))
    changed = replace(result, steps=(revised, *result.steps[1:]))
    assert replay.first_difference([result], [changed]) == (
        f"dinner · scenario step 1 — after.balances[member {maya.id}].cents changed."
    )


def test_replay_detects_stale_payment_details_after_a_correction() -> None:
    result = run(case_wrong_recipient)
    edit = result.focus
    assert edit is not None
    stale = replace(edit.after, payments=edit.before.payments)
    revised = replace(edit, _after=FixedSnapshot(stale))
    changed = replace(result, steps=tuple(revised if s is edit else s for s in result.steps))
    difference = replay.first_difference([result], [changed])
    assert difference is not None and "after.payments" in difference and "recipient" in difference


def test_replay_detects_a_copied_snapshot_after_a_rejection() -> None:
    result = run(case_rejected_edit_preserves_settlement)
    trial = result.focus
    assert trial is not None and isinstance(trial.observation, Rejected)
    assert trial.before is trial.after
    copied = replace(trial, _after=FixedSnapshot(replace(trial.after)))
    changed = replace(result, steps=tuple(copied if s is trial else s for s in result.steps))
    assert replay.first_difference([result], [changed]) == (
        f"{result.story_id} · scenario step {trial.location.number} "
        "— after references a different snapshot."
    )


def test_replay_detects_a_changed_commitment_with_identical_snapshots() -> None:
    result = run(case_rejected_edit_preserves_settlement)
    trial = result.focus
    assert trial is not None and isinstance(trial.observation, Rejected)
    # A different source can return the very same snapshot.
    committed = replace(trial, _after=FixedSnapshot(trial.after))
    assert not trial.committed and committed.committed
    assert committed.before is committed.after
    changed = replace(result, steps=tuple(committed if s is trial else s for s in result.steps))
    assert replay.first_difference([result], [changed]) == (
        f"{result.story_id} · scenario step {trial.location.number} — committed changed."
    )
