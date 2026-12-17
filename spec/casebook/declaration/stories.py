"""Scenario and fixture declarations, including their starting points."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from inspect import getdoc, isgeneratorfunction
from typing import overload

lazy from .actions import RecordedAction
lazy from .steps import GroupedSteps, Steps
lazy from .vocabulary import CircleSpec


@dataclass(frozen=True)
class Fixture:
    """A reusable starting history for one group.

    Setup starts with the declared Circle or its parent fixture, then applies these
    recorded actions in order. Each use builds its own group state. If a fixture
    action fails, the run ends at that fixture step.
    """

    id: str
    title: str
    start: CircleSpec | Fixture
    steps: tuple[RecordedAction, ...]


type CircleStart = CircleSpec | Fixture
"""The starting point for one group: its founding members or a fixture that supplies earlier
actions.
"""

type GroupStarts = Mapping[str, CircleStart]
"""Starting points keyed by the local group names used with in_group(). Each key gets its own
state.
"""

type Start = CircleStart | GroupStarts
"""A story starts with one group or a mapping of local keys to groups. A mapping selects scoped
steps even when it has a single key.
"""


@dataclass(frozen=True)
class Scenario:
    """A named story with a starting point and a generator function.

    The ID must contain a non-whitespace character. Each collection enforces
    uniqueness within its own scope. The first docstring line is the title.
    The remaining paragraphs form an optional description.

    Each run builds the starting groups and opens a fresh generator after fixture
    setup succeeds. Each yielded step sees the state produced by the steps before it.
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
    """Declare a story for collection and later execution.

    Pytest uses the nonempty ID to collect and select the story. Give the
    generator a one-line title in its docstring. After a blank line, add a
    description when the example needs context. The decorator reads both at
    collection time. The runner opens a fresh iterator for each execution.

    Use Steps for one Circle or fixture. A starting-group mapping is copied at
    declaration and requires GroupedSteps. Select a key with in_group(key) for
    every step, even when the mapping contains just one Circle.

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
