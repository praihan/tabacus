"""Combine checks and select the Circle for a declaration.

    Declaration                  Meaning
    entry                        Attempt an action
    entry.expect(a, b)           Attempt once, then check a and b
    expect(a, b)                 Check the current snapshot

A grouped story wraps the entire declaration with in_group(key).
The action and all attached checks then belong to that Circle.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass

from .actions import ActionStep, RecordedAction
from .expectations import Check


@dataclass(frozen=True)
class Expectations:
    """One or more ordered comparisons at the same point in one Circle's history."""

    checks: tuple[Check, *tuple[Check, ...]]


def expect(first: Check, /, *others: Check) -> Expectations:
    """Check one or more facts against the same unchanged snapshot.

    Each check receives its own verdict. The first failure stops the story.
    """
    return Expectations((first, *others))


type DeclaredStep = RecordedAction | ActionStep | Expectations
"""One declaration for a single Circle. Use in_group() to select its Circle in a grouped story."""


@dataclass(frozen=True)
class ScopedStep:
    """A declaration paired with the local key of its selected Circle."""

    key: str
    step: DeclaredStep


def in_group(key: str) -> Callable[[DeclaredStep], ScopedStep]:
    """Bind a declaration to one Circle in a grouped story.

    Each declaration selects its own Circle. The selection applies
    to the entire declaration, including attached checks, and has
    no effect on subsequent declarations.

    A mapping of starting points requires explicit selection even
    when it contains only one Circle.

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
"""Yield declarations directly for a single Circle or fixture."""

type GroupedSteps = Iterator[ScopedStep]
"""Select a Circle for each declaration using in_group(key)."""
