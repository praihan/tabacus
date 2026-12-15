"""Declarations for individual attempts, their checks and their Circle."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from functools import wraps
from inspect import isgeneratorfunction
from typing import overload

from .expectations import Check, Rejects
from .vocabulary import Member, RecordedAction

type CircleStep = RecordedAction | Rejects | Check
"""One attempt or comparison in the execution trace."""


@dataclass(frozen=True)
class Expectations:
    """Ordered comparisons at the same point in one Circle's history."""

    checks: tuple[Check, ...]


@dataclass(frozen=True)
class ActionStep:
    """One attempted edit, optionally followed by checks on the resulting state."""

    attempt: RecordedAction | Rejects
    checks: tuple[Check, ...] = ()
    focus_member: Member | None = None
    commentary: str | None = None

    def focus_on(self, member: Member, *, note: str | None = None) -> ActionStep:
        """Select the member and attempt a replay opens on, keeping any existing note."""
        if not isinstance(member, Member):
            raise TypeError("A focus needs a member.")
        if self.focus_member is not None:
            raise ValueError("A step may have only one focus.")
        focused = replace(self, focus_member=member)
        return focused if note is None else focused.with_note(note)

    def with_note(self, text: str) -> ActionStep:
        """Explain the attempt without changing its checks or focus."""
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Supply a nonempty note.")
        if self.commentary is not None:
            raise ValueError("A step already has a note.")
        return replace(self, commentary=text)


@overload
def expect(first: Rejects, /) -> ActionStep: ...


@overload
def expect(first: Check, /, *others: Check) -> Expectations: ...


def expect(first: Check | Rejects, /, *others: Check) -> Expectations | ActionStep:
    """Check one or more facts in order, or attempt a single expected rejection.

    Each comparison has its own verdict. A rejection tries an edit, so it
    occupies its own step and can carry a focus or a note.
    """
    if isinstance(first, Rejects):
        if others:
            raise TypeError("Declare an expected rejection on its own.")
        return ActionStep(first)
    checks = (first, *others)
    for check in checks:
        if not isinstance(check, Check):
            raise TypeError(
                f"expect() received {type(check).__name__}. Supply a check such as jo.is_settled()."
            )
    return Expectations(checks)


def step[**P](declare: Callable[P, Steps]) -> Callable[P, ActionStep]:
    """Build an immutable declaration for one attempt and its shared checks.

    A step may delegate to another step. Its checks follow the delegated
    checks. Apply a Circle to the whole step at the call site.
    """
    name = getattr(declare, "__name__", "helper")
    if not isgeneratorfunction(declare):
        raise TypeError("@step needs a generator function that yields an action.")

    @wraps(declare)
    def build(*args: P.args, **kwargs: P.kwargs) -> ActionStep:
        items = declare(*args, **kwargs)
        first = next(items, None)
        if isinstance(first, RecordedAction):
            first = ActionStep(first)
        if not isinstance(first, ActionStep):
            raise TypeError(
                f"@step {name} must start with one unscoped action or expected rejection."
            )
        checks = list(first.checks)
        for item in items:
            if not isinstance(item, Expectations):
                raise TypeError(
                    f"@step {name} allows only checks after its action. Use yield from for multiple actions."
                )
            checks.extend(item.checks)
        return replace(first, checks=tuple(checks))

    return build


type DeclaredStep = RecordedAction | ActionStep | Expectations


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


type Step = DeclaredStep | ScopedStep
"""One item a story can yield. A step with a group key acts on that group. An unkeyed step acts
on the story's single unkeyed start.
"""

type Steps = Iterator[Step]
"""An iterator over the steps of one scenario execution. The runner requests the next item only
after the preceding step passes.
"""
