"""Run a Casebook declaration against the public Tabacus model."""

from collections.abc import Mapping
from typing import overload

from tabacus import Circle, Edit

from .declarations import CircleStart, Fixture, GroupStarts, Scenario
from .steps import CircleStep, ScopedStep


def _build(start: CircleStart) -> Circle:
    return run(start) if isinstance(start, Fixture) else start


def _advance(circle: Circle, step: CircleStep) -> Circle:
    if isinstance(step, Edit):
        return circle.with_change(step.change, by=step.by, recorded_at=step.recorded_at)
    step.check(circle)
    return circle


@overload
def run(story: Fixture | Scenario[CircleStart]) -> Circle: ...


@overload
def run(story: Scenario[GroupStarts]) -> frozendict[str, Circle]: ...


def run(story: Fixture | Scenario) -> Circle | frozendict[str, Circle]:
    """Return the final Circle, or the final Circle for every key in a mapped start."""
    state: Circle | dict[str, Circle]
    if isinstance(story.start, Mapping):
        state = {key: _build(start) for key, start in story.start.items()}
    else:
        state = _build(story.start)
    number = 1
    try:
        steps = iter(story.steps) if isinstance(story.steps, tuple) else story.steps()
        for step in steps:
            if isinstance(state, dict):
                if not isinstance(step, ScopedStep):
                    raise TypeError("Choose a group with in_group(key)(step).")
                if step.key not in state:
                    raise ValueError(f"Unknown group key {step.key!r}.")
                state[step.key] = _advance(state[step.key], step.step)
            else:
                if isinstance(step, ScopedStep):
                    raise TypeError(
                        f"Group key {step.key!r} requires a mapping of starting fixtures."
                    )
                state = _advance(state, step)
            number += 1
    except (AssertionError, TypeError, ValueError) as error:
        error.add_note(f"Casebook {story.id}, step {number}: {story.title}")
        raise
    return frozendict(state) if isinstance(state, dict) else state
