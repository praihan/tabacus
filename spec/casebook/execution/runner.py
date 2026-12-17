"""Execute each yielded step once against its selected group."""

from collections.abc import Mapping
from typing import assert_never

from ..declaration.actions import ActionStep, RecordedAction
from ..declaration.expectations import Rejects
from ..declaration.steps import Expectations, ScopedStep
from ..declaration.stories import CircleStart, Fixture, Scenario
from ..results import AttemptResult, CheckResult, Groups, Location, RunResult, StepResult
from .adapter import CircleAdapter
from .observations import observe
lazy from ..declaration.vocabulary import CircleSpec


def _setup(start: CircleStart) -> tuple[CircleSpec, tuple[Fixture, ...]]:
    fixtures: list[Fixture] = []
    while isinstance(start, Fixture):
        fixtures.append(start)
        start = start.start
    return start, tuple(reversed(fixtures))


class _Run:
    def __init__(self) -> None:
        self.groups: dict[str | None, CircleAdapter] = {}
        self.steps: list[StepResult] = []
        self.focused = False

    def snapshots(self) -> Groups:
        return frozendict((key, adapter.snapshot) for key, adapter in self.groups.items())

    def attempt(self, step: ActionStep, location: Location) -> AttemptResult:
        """Commit ordinary actions and discard the candidate for an expected rejection."""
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
    """Run a fixture or scenario and return its group states and executed steps.

    A run creates independent groups, applies their fixtures in order from oldest to
    newest within each group, then opens a fresh story iterator. The runner applies
    one yielded step before requesting the next. A failed verdict ends the run and is
    included in the result.

    A Tabacus rejection is a step outcome. Checks only observe the current
    snapshot. An action in a check position raises TypeError. Authoring errors
    propagate with the step location.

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
