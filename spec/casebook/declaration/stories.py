"""Declare reusable starting histories and executable scenarios.

    CircleSpec ──► Fixture ──► Fixture ──► Scenario
                      │
                      └──────────────────► Another scenario

A fixture supplies an ordered history for one Circle. Fixtures can
build on earlier fixtures and be shared across stories.

At declaration, @scenario captures the story's metadata, starting
points and generator function.

At execution, the runner creates fresh Circles, applies their fixture
histories and opens a new generator. Reusing a fixture or scenario
never carries ledger state between runs.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from inspect import getdoc, isgeneratorfunction
from typing import overload

from .actions import RecordedAction
from .steps import GroupedSteps, Steps
from .vocabulary import CircleSpec


@dataclass(frozen=True)
class Fixture:
    """A reusable sequence of recorded actions for one Circle.

    Setup begins with a founding Circle or a parent fixture.
    A failed setup action ends the run before the scenario begins.
    """

    id: str
    title: str
    start: CircleSpec | Fixture
    steps: tuple[RecordedAction, ...]


type CircleStart = CircleSpec | Fixture
"""A founding Circle or a reusable starting history."""

type GroupStarts = Mapping[str, CircleStart]
"""Independent starting points identified by local group keys."""

type Start = CircleStart | GroupStarts
"""A single starting point or a mapping requiring scoped steps."""


@dataclass(frozen=True)
class Scenario:
    """A named story with starting points and a generator function.

    Scenario requires a nonblank ID. Each collection enforces uniqueness
    within its own scope. The runner requests each declaration only after
    the preceding declaration passes.
    """

    id: str
    title: str
    start: Start
    steps: Callable[[], Steps | GroupedSteps]
    description: str | None = None

    def __post_init__(self) -> None:
        if not self.id.strip():
            raise ValueError("Supply a nonempty scenario ID.")


type _Decorator[S] = Callable[[Callable[[], S]], Scenario]


@overload
def scenario(*, id: str, start: CircleStart) -> _Decorator[Steps]: ...


@overload
def scenario(*, id: str, start: GroupStarts) -> _Decorator[GroupedSteps]: ...


def scenario(*, id: str, start: Start) -> _Decorator[Steps] | _Decorator[GroupedSteps]:
    """Declare a generator function as a Casebook scenario.

    The first line of its docstring becomes the title. Subsequent
    paragraphs supply an optional description.

    Use Steps for a single Circle or fixture. A mapping of starting
    points is copied at declaration and requires GroupedSteps,
    even when it contains only one key.

    A missing title or blank ID raises ValueError. Decorating a
    non-generator function raises TypeError.

    >>> from casebook import GroupedSteps, circle, expect, group, in_group, member
    >>> from casebook.execution import run
    >>> home = circle("Home", members=(member("Jo", id=1),))
    >>> @scenario(id="home.start", start={"home": home})
    ... def story() -> GroupedSteps:
    ...     "Home starts settled."
    ...     yield in_group("home")(expect(group.everyone_is_settled()))
    >>> run(story).steps[0].location.group_key
    'home'
    """

    starting_points = frozendict(start) if isinstance(start, Mapping) else start

    def declare(story: Callable[[], Steps | GroupedSteps]) -> Scenario:
        if not isgeneratorfunction(story):
            raise TypeError(f"Scenario {id!r} needs a generator function that yields steps.")
        doc = (getdoc(story) or "").strip()
        if not doc:
            raise ValueError(f"Scenario {id!r} needs a docstring for its title.")
        title, _, body = doc.partition("\n")
        return Scenario(
            id=id,
            title=title.rstrip(),
            start=starting_points,
            steps=story,
            description=body.strip("\n") or None,
        )

    return declare
