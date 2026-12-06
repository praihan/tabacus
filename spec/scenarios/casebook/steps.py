"""Steps a Casebook story can yield and how they select a Circle."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass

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
