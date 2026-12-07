"""The declaration and rendering APIs also work in a process without the model."""

import subprocess
import sys
from pathlib import Path

import pytest

from casebook import (
    Steps,
    cents,
    circle,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    member,
    scenario,
)
from casebook.declaration.steps import BalanceEquals
from casebook.execution import run
from casebook.reporting import render_failure
from casebook.results import Comparison, Groups, Location, Rejected, RunResult, Snapshot, StepResult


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
from scenarios.expenses.test_charge_corrections import case_multiple_payers_must_cover_increase
jo = member("Jo", id=1)
maya = member("Maya", id=2)
start = circle("Home", members=(jo, maya))
invalid = jo.pays(maya, cents(0), on="2026-09-01", id="zero").recorded_by(jo, at="2026-09-01T12:00:00Z")
expect(group).rejects(invalid, because="Expected reason")
assert case_multiple_payers_must_cover_increase.description
assert "tabacus_rules" not in sys.modules
assert "casebook.execution" not in sys.modules
assert "pytest" not in sys.modules
"""
    subprocess.run(
        [sys.executable, "-B", "-c", script], cwd=Path(__file__).resolve().parents[2], check=True
    )


def test_failed_trace_and_snapshots_come_from_the_same_run() -> None:
    jo, maya = member("Jo", id=1), member("Maya", id=2)
    parking = expense("parking")

    @scenario(id="test.parking_trace", start=circle("Garage", members=(jo, maya)))
    def story() -> Steps:
        """A failed balance check shows the member's share and contribution.

        Maya paid $20 toward her $45 share.
        """
        yield parking.charge(
            dollars(80),
            on="2026-09-12",
            paid_by={jo: dollars(60), maya: dollars(20)},
            split=equal_shares(jo, maya),
        ).recorded_by(jo, at="2026-09-12T18:00:00Z")
        yield expect(group).rejects(
            parking.correct_charge(dollars(90)).recorded_by(maya, at="2026-09-13T10:00:00Z"),
            because="Payer amounts total 8000 cents. The expense charge is 9000 cents.",
        )
        yield parking.correct_charge(
            dollars(90), paid_by={jo: dollars(70), maya: dollars(20)}
        ).recorded_by(maya, at="2026-09-13T10:05:00Z")
        yield expect(maya).owes(dollars(45))
        pytest.fail("The runner resumed after the wrong balance.")

    result = run(story)
    _, refusal, correction, failure = result.steps
    assert refusal.passed and isinstance(refusal.observation, Rejected)
    assert refusal.before is refusal.after
    assert refusal.after.expenses[parking.id].charge == dollars(80)
    assert correction.passed and not failure.passed
    assert correction.after is failure.before is failure.after is result.final[None]
    bill = result.final[None].expenses[parking.id]
    assert bill.shares[maya] == dollars(45)
    assert bill.paid_by[maya] == dollars(20)

    text = render_failure(result)
    assert text.splitlines()[0] == f"{story.id} · {story.title}"
    assert result.description and result.description not in text
    assert "rejected as expected" in text and "correct charge to $90.00" in text
    assert "Expected 'Maya owes $45.00', observed 'Maya owes $25.00'." in text
    assert "parking: Maya's share $45.00, paid $20.00." in text
