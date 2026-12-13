"""Execute trusted Casebook candidates and render evidence from the captured runs."""

from collections.abc import Iterator
from pathlib import Path
from runpy import run_path

from casebook import Money, Scenario
from casebook.declaration import vocabulary as v
from casebook.execution import run
from casebook.reporting import render_failure
from casebook.results import Accepted, Rejected, RunResult

from .candidates import Candidate


def stories(path: Path) -> Iterator[Scenario]:
    """Read the same case_* declarations that Casebook collects in the accepted suite."""
    for name, case in run_path(str(path)).items():
        if name.startswith("case_") and isinstance(case, Scenario):
            yield case


def run_cases(candidate: Candidate, seen: set[str]) -> list[RunResult]:
    """Run each case_* story once. Share seen across a batch to detect duplicate IDs."""
    results = []
    for case in stories(candidate.folder / "cases.py"):
        if case.id in seen:
            raise ValueError(f"Duplicate candidate ID {case.id}")
        seen.add(case.id)
        results.append(run(case))
    if not results:
        raise ValueError(f"{candidate.folder.name} has no case_* scenarios.")
    return results


def _money(amount: Money) -> str:
    """Format a payment or charge in dollars, preserving both digits of the cents."""
    units, coins = divmod(amount.cents, 100)
    return f"${units:,}.{coins:02}"


def _action(edit: v.RecordedAction) -> str:
    """Name who paid whom, or who recorded the expense or split change."""
    action = edit.action
    if isinstance(action, v.Pay):
        return f"{action.sender.name} paid {action.recipient.name} {_money(action.amount)}"
    if isinstance(action, (v.Charge, v.CorrectCharge)):
        verb = "entered" if isinstance(action, v.Charge) else "corrected"
        return f"{edit.recorder.name} {verb} {action.expense.id} at {_money(action.amount)}"
    return f"{edit.recorder.name} updated split {action.definition.split_id}"


def render(result: RunResult, *, detail: bool = False) -> str:
    """Show the verdict, optionally tracing each action and its suggested payments.

    A failure always includes the Casebook trace. Opening a timeline never reruns a story.
    """
    if not result.passed:
        return render_failure(result)
    lines = [f"PASS  {result.title}"]
    if not detail:
        return lines[0]
    for step in result.steps:
        obs = step.observation
        if isinstance(obs, Rejected):
            lines.append(f"  Rejected - {obs.reason}")
        elif isinstance(obs, Accepted):
            plan = ", ".join(
                f"{p.sender.name} -> {p.recipient.name} {_money(p.amount)}"
                for p in step.after.suggestions
            )
            lines.append(f"  [{step.after.name}] {_action(obs.edit)}")
            lines.append(f"    {plan or 'No suggested payments'}")
    return "\n".join(lines)
