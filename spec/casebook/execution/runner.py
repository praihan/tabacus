"""Execute a Casebook story in declaration order.

A single yield can produce several numbered results.

    yield payment.expect(check_a, check_b)
              │
              ├── Step 1   AttemptResult
              ├── Step 2   CheckResult
              └── Step 3   CheckResult

The runner attempts the action once. If the attempt passes, each
attached check sees the resulting snapshot. Standalone expectations
produce only check results.

Execution stops at the first failed verdict. Earlier committed edits
remain in the ledger, even when a check attached to the same action
fails. The generator never resumes after a failure.

Each Circle has independent state. Step numbers follow execution order
across Circles and restart for each fixture or scenario.

See AttemptResult in results.py for the distinction between acceptance,
commitment and passing an expectation.
"""

from collections.abc import Mapping
from typing import assert_never

from ..declaration.actions import ActionStep, RecordedAction
from ..declaration.expectations import Rejects
from ..declaration.steps import Expectations, ScopedStep
from ..declaration.stories import CircleStart, Fixture, Scenario
from ..declaration.vocabulary import CircleSpec
from ..results import AttemptResult, CheckResult, Groups, Location, RunResult, StepResult
from .adapter import CircleAdapter
from .observations import observe


def _setup(start: CircleStart) -> tuple[CircleSpec, tuple[Fixture, ...]]:
    """Unwind a fixture chain into its founding Circle and oldest-first setup order."""
    fixtures: list[Fixture] = []
    while isinstance(start, Fixture):
        fixtures.append(start)
        start = start.start
    return start, tuple(reversed(fixtures))


class _Run:
    """Mutable execution state shared by fixture setup and the scenario.

    Each group holds its latest immutable CircleAdapter. Replacing an
    adapter advances that Circle while preserving earlier snapshots.
    The step history and focus constraint span the entire run.
    """

    def __init__(self) -> None:
        self.groups: dict[str | None, CircleAdapter] = {}
        self.steps: list[StepResult] = []
        self.focused = False

    def snapshots(self) -> Groups:
        return frozendict((key, adapter.snapshot) for key, adapter in self.groups.items())

    def attempt(self, step: ActionStep, location: Location) -> AttemptResult:
        """Attempt an edit and decide whether to retain the candidate Circle.

        A rejection trial always preserves the current adapter.
        Focus and commentary belong to the attempt alone.
        """
        key = location.group_key
        adapter = self.groups[key]
        before = adapter.snapshot
        member = step.focus_member
        if member is not None:
            if self.focused:
                raise ValueError(f"{location.story_id} may have only one focus across all Circles.")
            if member not in before.balances:
                raise ValueError(f"Focus member {member.name} does not belong to {before.name}.")
            self.focused = True

        match step.attempt:
            case RecordedAction() as action:
                self.groups[key], observation = adapter.attempt(action)
            case Rejects(action):
                # A rejection trial must leave the ledger unchanged, even on acceptance.
                _, observation = adapter.attempt(action)
            case _:
                assert_never(step.attempt)
        return AttemptResult(
            location,
            step.attempt,
            observation,
            before,
            self.groups[key].snapshot,
            member,
            step.commentary,
        )

    def play(self, story: Fixture | Scenario, *, fixture_key: str | None = None) -> bool:
        """Execute one fixture or scenario, returning whether every step passed.

        A fixture inherits the Circle selected by its caller. A grouped
        scenario selects a Circle explicitly for each declaration.

        Record each result before checking its verdict so the first
        failure remains available for inspection. Authoring errors
        propagate with their execution location.
        """
        number = 1
        key = fixture_key
        scoped = isinstance(story.start, Mapping)
        try:
            match story:
                case Fixture():
                    phase, steps = "fixture", story.steps
                case Scenario():
                    phase, steps = "scenario", story.steps()
                case _:
                    assert_never(story)
            for declared in steps:
                match declared:
                    case ScopedStep(key, item):
                        if not scoped:
                            raise TypeError(
                                f"Group key {key!r} requires a mapping of starting fixtures."
                            )
                        if key not in self.groups:
                            raise ValueError(f"Unknown group key {key!r}.")
                    case item:
                        if scoped:
                            raise TypeError("Choose a group with in_group(key)(step).")
                        key = fixture_key

                # A declaration contains at most one attempt followed by zero or more checks.
                match item:
                    case RecordedAction():
                        step, checks = ActionStep(item), ()
                    case ActionStep():
                        step, checks = item, item.checks
                    case Expectations():
                        step, checks = None, item.checks
                    case _:
                        assert_never(item)

                if step is not None:
                    location = Location(story.id, phase, number, key)
                    attempt = self.attempt(step, location)
                    self.steps.append(attempt)
                    if not attempt.passed:
                        return False
                    number += 1

                adapter = self.groups[key]
                for check in checks:
                    location = Location(story.id, phase, number, key)
                    result = CheckResult(location, observe(adapter, check), adapter.snapshot)
                    self.steps.append(result)
                    if not result.passed:
                        return False
                    number += 1
                key = fixture_key
        except Exception as error:
            # Programming and authoring errors retain their exception and traceback.
            scope = f" [{key}]" if key is not None else ""
            error.add_note(f"Casebook {story.id}, step {number}{scope}: {story.title}")
            raise
        return True


def run(story: Fixture | Scenario) -> RunResult:
    """Execute a fixture or scenario once and return its recorded results.

    Create every founding Circle before applying fixture actions.
    Run fixtures in group declaration order, oldest first within
    each group. Open a fresh scenario generator only after setup passes.

    A failed expectation returns a partial RunResult containing the
    failure. Authoring and programming errors propagate as exceptions.
    An action in a check position raises TypeError.

    >>> from casebook import Steps, circle, expect, group, member, scenario
    >>> from casebook.execution import run
    >>> jo = member("Jo", id=1)
    >>> @scenario(id="groups.start_settled", start=circle("Home", members=(jo,)))
    ... def story() -> Steps:
    ...     "The founding member starts settled."
    ...     yield expect(group.everyone_is_settled())
    >>> result = run(story)
    >>> result.passed, len(result.steps), result.initial == result.final
    (True, 1, True)
    >>> isinstance(result.steps[0], CheckResult), result.attempts
    (True, ())
    """
    match story:
        case Fixture():
            start, description = story, None
        case Scenario():
            start, description = story.start, story.description
        case _:
            assert_never(story)
    match start:
        case Mapping():
            groups = start.items()
        case _:
            groups = ((None, start),)

    state = _Run()
    setup: list[tuple[str | None, Fixture]] = []
    for key, starting_point in groups:
        circle, fixtures = _setup(starting_point)
        state.groups[key] = CircleAdapter.create(circle)
        setup.extend((key, f) for f in fixtures)
    initial = state.snapshots()
    for key, fixture in setup:
        if not state.play(fixture, fixture_key=key):
            break
    else:
        match story:
            case Scenario():
                state.play(story)
    return RunResult(
        story_id=story.id,
        title=story.title,
        initial=initial,
        steps=tuple(state.steps),
        description=description,
    )
