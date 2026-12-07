"""Scenario and fixture declarations, including their starting points."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from inspect import getdoc, isgeneratorfunction

from .steps import Steps
from .vocabulary import CircleSpec, RecordedAction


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

    The first docstring line is the title. The remaining paragraphs form an optional
    description. Both are available before the story runs.

    Each run builds the starting groups and opens a fresh generator after fixture
    setup succeeds. Each yielded step sees the state produced by the steps before it.
    """

    id: str
    title: str
    start: Start
    steps: Callable[[], Steps]
    description: str | None = None


def scenario(*, id: str, start: Start) -> Callable[[Callable[[], Steps]], Scenario]:
    """Declare a story for collection and later execution.

    Give the generator a one-line title in its docstring. After a blank line, add a
    description when the example needs context. The decorator reads both at collection
    time. The runner opens a fresh iterator for each execution. Pytest uses the ID
    to collect and select the story.

    A starting-group mapping is copied at declaration. Use in_group(key) for every
    story step when the start is a mapping.
    """

    starting_points = frozendict(start) if isinstance(start, Mapping) else start

    def declare(story: Callable[[], Steps]) -> Scenario:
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
