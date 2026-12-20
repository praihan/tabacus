"""Organize a recorded Casebook execution into Circle-local events.

A story can interleave actions across several Circles. Each Circle
has its own event numbering, starting with its founding ledger.

    Recorded step                  Home    Studio
    Founding                         0        0
    Home records paint               1
    Studio records paint                      1
    Home corrects paint              2
    Check Jo's balance

Every attempted action creates an event, including fixture actions
and rejected edits. Checks create no events.

An uncommitted attempt preserves the preceding snapshot while
remaining independently inspectable.

    Event                          Snapshot
    0   Founding ─────────────────► A
    1   Record expense ───────────► B
    2   Rejected correction ──────► B
    3   Record payment ───────────► C

Each step must begin with the exact snapshot left by its Circle's
preceding event.

A destination identifies an execution, event and member. Resolve it
using the original execution and attempt objects because repeated
actions can have identical values and timestamps.
"""

from dataclasses import dataclass

from casebook import Member
from casebook.declaration.expectations import Rejects
from casebook.results import AttemptResult, CheckResult, RunResult, Snapshot

from ._presentation import Case, Focus


@dataclass(frozen=True)
class Stop:
    """One navigable event in a Circle's history."""

    group: str | None
    """Local Circle key. None for a story with an unkeyed starting Circle."""

    position: int
    """Zero for the founding ledger, then one per attempted action."""

    state: Snapshot
    """Ledger at this event. An uncommitted attempt preserves the prior snapshot."""

    attempt: AttemptResult | None = None
    """The original recorded attempt. Only the founding event has no attempt."""

    @property
    def before(self) -> Snapshot:
        """The prior ledger, or the founding ledger at event zero."""
        return self.attempt.before if self.attempt else self.state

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
    """Index one execution by Circle and attempt, checking snapshot continuity.

    A failed execution opens at the failed step even if it reached
    an earlier review focus.
    """

    def __init__(self, case: Case, *, index: int = 0) -> None:
        self.case = case
        self.index = index
        run = case.run
        self.label = case.label or run.title
        self.failure = None if run.passed else run.steps[-1]
        self.circles = {key: [Stop(key, 0, state)] for key, state in run.initial.items()}
        self._attempts: dict[int, Stop] = {}
        for number, step in enumerate(run.steps, start=1):
            group = step.location.group_key
            stops = self.circles.get(group)
            if not stops or step.before is not stops[-1].state:
                raise ValueError(f"{run.story_id} step {number} does not follow its Circle.")
            if isinstance(step, CheckResult):
                continue
            if step.committed and (isinstance(step.step, Rejects) or not step.passed):
                raise ValueError("A rejection trial or failed action cannot commit an edit.")
            stop = Stop(group, len(stops), step.after, step)
            stops.append(stop)
            self._attempts[id(step)] = stop

        final = run.final
        for key, stops in self.circles.items():
            if stops[-1].state is not final[key]:
                raise ValueError(
                    f"The final ledger does not match the last event in {run.story_id}."
                )

        self.focus = self.resolve(case.at) if run.passed and (case.at or run.focus) else None

    def resolve(self, at: Focus | None = None) -> Destination:
        """Use the explicit focus, then Case.at, then the recorded Casebook focus.

        Resolve the member against the event's Circle for its local name.
        Raise ValueError for a missing focus, an attempt from another
        execution or a member outside the Circle.
        """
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
    """Index timelines by execution identity in case menu order.

    Include at least one execution, each at most once. Comparison
    links must target another execution in the same walkthrough.
    """
    if not stories:
        raise ValueError("The viewer needs at least one replay.")
    selected: dict[int, Timeline] = {}
    for index, story in enumerate(stories):
        case = story if isinstance(story, Case) else Case(story)
        if id(case.run) in selected:
            raise ValueError("Include each recorded run only once in a walkthrough.")
        selected[id(case.run)] = Timeline(case, index=index)
    for timeline in selected.values():
        case = timeline.case
        if timeline.focus and case.compare_to and id(case.compare_to) not in selected:
            raise ValueError(f"{case.run.story_id} must link to a run in this walkthrough.")
    return selected
