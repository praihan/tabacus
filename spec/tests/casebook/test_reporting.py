"""The declaration and rendering APIs also work in a process without the model."""

import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from casebook import Steps, cents, dollars, expect, member
from casebook.declaration.steps import BalanceEquals
from casebook.execution import run
from casebook.reporting import render_failure
from casebook.results import Comparison, Groups, Location, Rejected, RunResult, Snapshot, StepResult
from scenarios.expenses.test_multiple_payers import case_correct_shared_parking_charge
from scenarios.fixtures.maya_and_jo import maya


def test_render_a_result_without_running_a_story() -> None:
    jo = member("Jo", id=1)
    maya = member("Maya", id=2)
    empty = frozendict()
    state = Snapshot("Home", frozendict({jo: cents(-1), maya: cents(1)}), (), empty, empty, (), ())
    groups: Groups = frozendict({None: state})
    location = Location("test.trace", "scenario", 1, None)
    check = BalanceEquals(jo, cents(0))
    step = StepResult(location, check, Comparison(cents(0), cents(-1)), False, state, state)
    trace = render_failure(RunResult("test.trace", "Jo has a balance.", groups, (step,), groups))
    assert "[Home] step 1" in trace
    assert "observed 'Jo owes $0.01'" in trace


def test_declaration_and_reporting_have_no_execution_dependency() -> None:
    script = """
import sys
from casebook import cents, circle, expect, group, member
from casebook.reporting import render_failure
from scenarios.expenses.test_multiple_payers import case_correct_shared_parking_charge
jo = member("Jo", id=1)
maya = member("Maya", id=2)
start = circle("Home", members=(jo, maya))
invalid = jo.pays(maya, cents(0), on="2026-09-01", id="zero").recorded_by(jo, at="2026-09-01T12:00:00Z")
expect(group).rejects(invalid, because="Expected reason")
assert "tabacus_rules" not in sys.modules
assert "casebook.execution" not in sys.modules
assert "pytest" not in sys.modules
"""
    subprocess.run(
        [sys.executable, "-B", "-c", script], cwd=Path(__file__).resolve().parents[2], check=True
    )


def test_failed_parking_trace_and_snapshots_come_from_the_same_run() -> None:
    story = case_correct_shared_parking_charge
    passing = run(story)
    refusal = passing.steps[5]
    assert passing.passed and refusal.passed and isinstance(refusal.observation, Rejected)
    assert refusal.before is refusal.after
    assert refusal.after.expenses["parking"].charge == dollars(80)

    def wrong_balance() -> Steps:
        for step in story.steps():
            if step == BalanceEquals(maya, dollars(-25)):
                yield expect(maya).owes(dollars(45))
                pytest.fail("The runner resumed after the wrong balance.")
            yield step

    result = run(replace(story, steps=wrong_balance))
    assert not result.passed and result.steps[-1].location.number == 12
    assert result.final == passing.final
    assert result.final[None].expenses["parking"].shares[maya] == dollars(45)
    assert result.final[None].expenses["parking"].paid_by[maya] == dollars(20)
    text = render_failure(result)
    assert "rejected as expected" in text and "correct charge to $90.00" in text
    assert "Expected 'Maya owes $45.00', observed 'Maya owes $25.00'." in text
    assert "parking: Maya's share $45.00, paid $20.00." in text
