"""Index recorded attempts once, preserving both execution and Circle order."""

from dataclasses import dataclass, field
from typing import assert_never

from casebook import Member
from casebook.declaration.expectations import Rejects
from casebook.results import AttemptResult, CheckResult, RunResult, Snapshot, StepResult

from ._presentation import Case, Focus


@dataclass
class Stop:
    """A selectable moment and the checks attached to it, including at event zero."""

    group: str | None
    position: int
    state: Snapshot
    attempt: AttemptResult | None = None
    step_index: int | None = None
    """Zero-based position in run.steps, absent for a founding snapshot."""
    checks: list[StepResult] = field(default_factory=list)

    @property
    def before(self) -> Snapshot:
        """The prior ledger, or the founding ledger at event zero."""
        return self.attempt.before if self.attempt else self.state

    @property
    def everyone_settled(self) -> bool:
        """Whether every recorded balance in this Circle is zero."""
        return all(balance.cents == 0 for balance in self.state.balances.values())

    @property
    def commentary(self) -> str | None:
        """The Casebook author's note for this event, if any."""
        return self.attempt.commentary if self.attempt else None


@dataclass(frozen=True)
class Destination:
    """An exact inspection point with the member from that Circle's ledger."""

    run: RunResult
    stop: Stop
    member: Member


class Timeline:
    """Keep references into one run. Only attempts create new stops."""

    def __init__(self, case: Case) -> None:
        self.case = case
        run = case.run
        self.circles = {key: [Stop(key, 0, state)] for key, state in run.initial.items()}
        self._attempts: dict[int, Stop] = {}
        for index, step in enumerate(run.steps):
            group = step.location.group_key
            stops = self.circles.get(group)
            if not stops or step.before is not stops[-1].state:
                raise ValueError(f"{run.story_id} step {index + 1} does not follow its Circle.")
            match step:
                case CheckResult():
                    stops[-1].checks.append(step)
                case AttemptResult():
                    stop = Stop(group, len(stops), step.after, step, index)
                    if isinstance(step.step, Rejects) or not step.passed:
                        if step.after is not step.before:
                            raise ValueError(
                                "A rejection trial or failed action cannot commit an edit."
                            )
                        stop.checks.append(step)
                    stops.append(stop)
                    self._attempts[id(step)] = stop
                case _:
                    assert_never(step)

        for key, stops in self.circles.items():
            if stops[-1].state is not run.final[key]:
                raise ValueError(
                    f"The final ledger does not match the last event in {run.story_id}."
                )

        self.focus = self.resolve(case.at) if run.passed and (case.at or run.focus) else None

    def resolve(self, at: Focus | None = None) -> Destination:
        """Choose the exact attempt for an authored link, even when timestamps tie."""
        run = self.case.run
        point = at or self.case.at
        step = point.step if point else run.focus
        if step is None:
            raise ValueError(f"{run.story_id} has no focus. Supply a Focus for this chapter.")
        stop = self._attempts.get(id(step))
        if stop is None:
            raise ValueError(f"Choose an attempt from this execution of {run.story_id}.")
        member = point.member if point else step.focus_member
        # Member equality uses the ID. A copied reference can carry another Circle's name.
        person = next((m for m in stop.state.balances if m == member), None)
        if person is None:
            raise ValueError(f"Choose a member of {stop.state.name}.")
        return Destination(run, stop, person)


def timelines(stories: tuple[RunResult | Case, ...]) -> dict[int, Timeline]:
    """Validate the selection in menu order. Object identities stay inside Python."""
    if not stories:
        raise ValueError("The viewer needs at least one replay.")
    selected: dict[int, Timeline] = {}
    for story in stories:
        case = story if isinstance(story, Case) else Case(story)
        if id(case.run) in selected:
            raise ValueError("Include each recorded run only once in a walkthrough.")
        selected[id(case.run)] = Timeline(case)
    for timeline in selected.values():
        case = timeline.case
        if timeline.focus and case.compare_to and id(case.compare_to) not in selected:
            raise ValueError(f"{case.run.story_id} must link to a run in this walkthrough.")
    return selected
