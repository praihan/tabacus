"""Named stories made of immutable model edits and snapshot expectations."""

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from inspect import getdoc, isgeneratorfunction
from typing import Generic, TypeVar, overload

from tabacus import Circle, Edit


@dataclass(frozen=True)
class Expectation:
    """A check evaluated against the selected Circle at this step."""

    check: Callable[[Circle], None]


type CircleStep = Edit | Expectation


@dataclass(frozen=True)
class ScopedStep:
    key: str
    step: CircleStep


def in_group(key: str) -> Callable[[CircleStep], ScopedStep]:
    """Return a reusable helper that scopes each step to this local group key."""

    def scope(step: CircleStep) -> ScopedStep:
        return ScopedStep(key, step)

    return scope


type Step = CircleStep | ScopedStep
type Steps = Iterator[Step]


@dataclass(frozen=True)
class Fixture:
    """An independently reusable start followed by recorded changes."""

    id: str
    title: str
    start: Circle | Fixture
    steps: tuple[Edit, ...]


type CircleStart = Circle | Fixture
type GroupStarts = Mapping[str, CircleStart]
type Start = CircleStart | GroupStarts
_Start_co = TypeVar("_Start_co", bound=Start, default=Start, covariant=True)


@dataclass(frozen=True)
class Scenario(Generic[_Start_co]):
    """A story whose expectations apply at their position in the sequence."""

    id: str
    title: str
    start: _Start_co
    steps: tuple[Step, ...] | Callable[[], Steps]


type Decorator[S: Start] = Callable[[Callable[[], Steps]], Scenario[S]]


@overload
def scenario(*, id: str, start: CircleStart) -> Decorator[CircleStart]: ...


@overload
def scenario(*, id: str, start: GroupStarts) -> Decorator[GroupStarts]: ...


def scenario(*, id: str, start: Start) -> Decorator[Start]:
    """Describe a story at collection time and keep its generator function for each run."""

    starting_points = frozendict(start) if isinstance(start, Mapping) else start

    def declare(story: Callable[[], Steps]) -> Scenario[Start]:
        if not isgeneratorfunction(story):
            raise TypeError(f"Scenario {id!r} needs a generator function that yields steps.")
        title = getdoc(story)
        if not title:
            raise ValueError(f"Scenario {id!r} needs a docstring for its title.")
        return Scenario(id=id, title=title, start=starting_points, steps=story)

    return declare
