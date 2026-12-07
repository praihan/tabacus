"""Scenario and fixture declarations, including their starting points."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from inspect import getdoc, isgeneratorfunction

from .steps import Steps
from .vocabulary import CircleSpec, RecordedAction


@dataclass(frozen=True)
class Fixture:
    """An independently reusable start followed by recorded changes."""

    id: str
    title: str
    start: CircleSpec | Fixture
    steps: tuple[RecordedAction, ...]


type CircleStart = CircleSpec | Fixture
type GroupStarts = Mapping[str, CircleStart]
type Start = CircleStart | GroupStarts


@dataclass(frozen=True)
class Scenario:
    """A story whose expectations apply at their position in the sequence."""

    id: str
    title: str
    start: Start
    steps: Callable[[], Steps]


def scenario(*, id: str, start: Start) -> Callable[[Callable[[], Steps]], Scenario]:
    """Describe a story at collection time and keep its generator function for each run."""

    starting_points = frozendict(start) if isinstance(start, Mapping) else start

    def declare(story: Callable[[], Steps]) -> Scenario:
        if not isgeneratorfunction(story):
            raise TypeError(f"Scenario {id!r} needs a generator function that yields steps.")
        title = getdoc(story)
        if not title:
            raise ValueError(f"Scenario {id!r} needs a docstring for its title.")
        return Scenario(id=id, title=title, start=starting_points, steps=story)

    return declare
