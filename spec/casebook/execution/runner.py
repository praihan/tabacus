"""Execute each yielded step once against its selected group."""

from collections.abc import Iterable, Mapping
from typing import assert_never

from ..declaration.actions import ActionStep, RecordedAction
from ..declaration.expectations import Check, Rejects
from ..declaration.steps import DeclaredStep, Expectations, ScopedStep
from ..declaration.stories import CircleStart, Fixture, Scenario
from ..declaration.vocabulary import CircleSpec
from ..results import AttemptResult, CheckResult, Groups, Location, RunResult, StepResult
from .adapter import CircleAdapter
from .observations import observe


def _expand(declaration: DeclaredStep) -> Iterable[ActionStep | Check]:
    """Wrap bare actions and give each attempt and check its own place in the trace."""
    match declaration:
        case RecordedAction():
            yield ActionStep(declaration)
        case ActionStep():
            yield declaration
            yield from declaration.checks
        case Expectations():
            yield from declaration.checks
        case _:
            assert_never(declaration)


def _advance(
    adapter: CircleAdapter, step: ActionStep | Check, location: Location
) -> tuple[CircleAdapter, StepResult]:
    before = adapter.snapshot
    match step:
        case ActionStep(attempt=attempt, focus_member=member, commentary=note):
            if member is not None and member not in before.balances:
                raise ValueError(f"Focus member {member.name} does not belong to {before.name}.")
        case check:
            return adapter, CheckResult(location, observe(adapter, check), before)

    match attempt:
        case RecordedAction():
            adapter, observation = adapter.attempt(attempt)
        case Rejects(action):
            _, observation = adapter.attempt(action)
        case _:
            assert_never(attempt)
    return adapter, AttemptResult(
        location, attempt, observation, before, adapter.snapshot, member, note
    )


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

    def snapshots(self) -> Groups:
        return frozendict((key, adapter.snapshot) for key, adapter in self.groups.items())

    def play(self, story: Fixture | Scenario, *, fixture_key: str | None = None) -> bool:
        is_fixture = isinstance(story, Fixture)
        scoped = isinstance(story.start, Mapping)
        number = 1
        key = fixture_key
        focused = False
        try:
            steps = story.steps if is_fixture else story.steps()
            for declared in steps:
                match scoped, declared:
                    case True, ScopedStep(key, item):
                        if key not in self.groups:
                            raise ValueError(f"Unknown group key {key!r}.")
                    case True, _:
                        raise TypeError("Choose a group with in_group(key)(step).")
                    case False, ScopedStep(key, _):
                        raise TypeError(
                            f"Group key {key!r} requires a mapping of starting fixtures."
                        )
                    case False, item:
                        key = fixture_key
                for step in _expand(item):
                    if isinstance(step, ActionStep) and step.focus_member is not None:
                        if focused:
                            raise ValueError(
                                f"{story.id} may have only one focus across all Circles."
                            )
                        focused = True
                    location = Location(
                        story.id, "fixture" if is_fixture else "scenario", number, key
                    )
                    self.groups[key], result = _advance(self.groups[key], step, location)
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

    A Tabacus rejection is a step outcome. A Python error in the story or an invalid
    group scope propagates with the step location.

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
    start = story if isinstance(story, Fixture) else story.start
    groups = start.items() if isinstance(start, Mapping) else ((None, start),)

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
        if isinstance(story, Scenario):
            state.play(story)
    return RunResult(
        story_id=story.id,
        title=story.title,
        initial=initial,
        steps=tuple(state.steps),
        description=story.description if isinstance(story, Scenario) else None,
    )
