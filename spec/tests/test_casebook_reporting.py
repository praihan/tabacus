"""The declaration and rendering APIs also work in a process without the model."""

import subprocess
import sys
from pathlib import Path

from scenarios.casebook import cents, member
from scenarios.casebook.declaration.steps import BalanceEquals
from scenarios.casebook.reporting import render_failure
from scenarios.casebook.results import Comparison, Groups, Location, RunResult, Snapshot, StepResult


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
from scenarios.casebook import cents, circle, expect, group, member
from scenarios.casebook.reporting import render_failure
from scenarios.cases.expenses.test_multiple_payers import case_correct_shared_parking_charge
jo = member("Jo", id=1)
maya = member("Maya", id=2)
start = circle("Home", members=(jo, maya))
invalid = jo.pays(maya, cents(0), on="2026-09-01", id="zero").recorded_by(jo, at="2026-09-01T12:00:00Z")
expect(group).rejects(invalid, because="Expected reason")
assert "tabacus" not in sys.modules
assert "scenarios.casebook.execution" not in sys.modules
assert "pytest" not in sys.modules
"""
    subprocess.run(
        [sys.executable, "-B", "-c", script], cwd=Path(__file__).resolve().parents[1], check=True
    )
