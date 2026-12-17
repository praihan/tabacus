"""Group standalone checks and select the Circle for a declaration."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass

from .actions import ActionStep, RecordedAction
lazy from .expectations import Check


@dataclass(frozen=True)
class Expectations:
    """One or more ordered comparisons at the same point in one Circle's history."""

    checks: tuple[Check, *tuple[Check, ...]]


def expect(first: Check, /, *others: Check) -> Expectations:
    """Check one or more facts against the current Circle without changing it.

    Each check has its own verdict. The first failure stops the story.
    """
    return Expectations((first, *others))


type DeclaredStep = RecordedAction | ActionStep | Expectations
"""One declaration for a single Circle. Use in_group() to select its Circle in a grouped story."""


@dataclass(frozen=True)
class ScopedStep:
    """A step paired with a local group key. The key selects which group the action
    changes or the expectation checks.
    """

    key: str
    step: DeclaredStep


def in_group(key: str) -> Callable[[DeclaredStep], ScopedStep]:
    """Bind a local group key to an action or expectation.

    Use this in a story whose start is a mapping. Every story step must select a
    declared key, including when the mapping has only one group. Stories with a
    single unkeyed start yield their steps directly.

    >>> from casebook import expect, group, in_group
    >>> home = in_group("home")
    >>> check = expect(group.everyone_is_settled())
    >>> step = home(check)
    >>> (step.key, step.step == check)
    ('home', True)
    """

    def scope(step: DeclaredStep) -> ScopedStep:
        return ScopedStep(key, step)

    return scope


type Steps = Iterator[DeclaredStep]
"""Steps for a single Circle. Yield actions and expectations directly."""

type GroupedSteps = Iterator[ScopedStep]
"""Steps for a scenario whose start is a mapping, even with only one key.
Select the Circle for each declaration with in_group(key). The runner requests
the next step only after the preceding one passes.
"""
