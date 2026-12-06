"""Named stories made of immutable model edits and snapshot expectations."""

from collections.abc import Callable
from dataclasses import dataclass

from tabacus import Circle, Edit


@dataclass(frozen=True)
class Expectation:
    """A check produced by expect(subject) and evaluated against one snapshot."""

    check: Callable[[Circle], None]


@dataclass(frozen=True)
class Fixture:
    """An independently reusable start followed by recorded changes."""

    id: str
    title: str
    start: Circle | Fixture
    steps: tuple[Edit, ...]


@dataclass(frozen=True)
class Scenario:
    """A story whose expectations apply at their position in the sequence."""

    id: str
    title: str
    start: Circle | Fixture
    steps: tuple[Edit | Expectation, ...]
