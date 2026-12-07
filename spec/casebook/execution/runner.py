"""Execute each yielded step once against its selected group."""

from collections.abc import Iterable, Mapping

from ..declaration.steps import CircleStep, Rejects, ScopedStep, Step
from ..declaration.stories import CircleStart, Fixture, Scenario
from ..declaration.vocabulary import CircleSpec, RecordedAction
from ..results import Accepted, Groups, Location, Rejected, RunResult, StepResult
from .observations import observe
from .tabacus import Ledger


def _advance(ledger: Ledger, step: CircleStep, location: Location) -> tuple[Ledger, StepResult]:
    before = ledger.snapshot
    if isinstance(step, (RecordedAction, Rejects)):
        action = step.attempt if isinstance(step, Rejects) else step
        attempt = ledger.attempt(action)
        if isinstance(attempt, Rejected):
            observation = attempt
            passed = isinstance(step, Rejects) and attempt.reason == step.because
        else:
            observation = Accepted(attempt.snapshot.history[-1])
            passed = isinstance(step, RecordedAction)
            if passed:
                ledger = attempt
    else:
        observation = observe(ledger, step)
        passed = observation.matches
    return ledger, StepResult(location, step, observation, passed, before, ledger.snapshot)


def _setup(start: CircleStart) -> tuple[CircleSpec, tuple[Fixture, ...]]:
    fixtures: list[Fixture] = []
    while isinstance(start, Fixture):
        fixtures.append(start)
        start = start.start
    return start, tuple(reversed(fixtures))


class _Run:
    def __init__(self) -> None:
        self.groups: dict[str | None, Ledger] = {}
        self.steps: list[StepResult] = []

    def snapshots(self) -> Groups:
        return frozendict((key, ledger.snapshot) for key, ledger in self.groups.items())

    def play(self, story: Fixture | Scenario, *, fixture_key: str | None = None) -> bool:
        is_fixture = isinstance(story, Fixture)
        scoped = not is_fixture and isinstance(story.start, Mapping)
        number = 1
        key = fixture_key
        try:
            steps: Iterable[Step] = story.steps if isinstance(story, Fixture) else story.steps()
            for declared in steps:
                if isinstance(declared, ScopedStep):
                    key = declared.key
                    if not scoped:
                        raise TypeError(
                            f"Group key {key!r} requires a mapping of starting fixtures."
                        )
                    if key not in self.groups:
                        raise ValueError(f"Unknown group key {key!r}.")
                    step = declared.step
                else:
                    if scoped:
                        raise TypeError("Choose a group with in_group(key)(step).")
                    step = declared
                location = Location(story.id, "fixture" if is_fixture else "scenario", number, key)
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
    ...     yield expect(group).everyone_is_settled()
    >>> result = run(story)
    >>> result.passed, len(result.steps), result.initial == result.final
    (True, 1, True)
    """
    if isinstance(story, Fixture):
        starts: Mapping[str | None, CircleStart] = {None: story}
    elif isinstance(story.start, Mapping):
        starts = dict(story.start)
    else:
        starts = {None: story.start}

    state = _Run()
    setup: list[tuple[str | None, Fixture]] = []
    for key, start in starts.items():
        circle, fixtures = _setup(start)
        state.groups[key] = Ledger.create(circle)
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
        final=state.snapshots(),
        description=story.description if isinstance(story, Scenario) else None,
    )
