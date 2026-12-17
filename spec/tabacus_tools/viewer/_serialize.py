"""Translate Casebook results into the viewer's JSON representation.

Each story stores its snapshots once. Steps refer to them by index,
so the viewer can tell when a check or rejected attempt left a Circle
unchanged, even if another Circle has identical balances.

Amounts remain integer cents. Calendar days and recording instants
retain their distinct ISO representations.
"""

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from typing import TypedDict, assert_never

from casebook import Member, Money
from casebook.results import AttemptResult, CheckResult, Groups, RunResult, Snapshot, StepResult
from tabacus_rules.dates import CalendarDate, Instant

type _Record = dict[str, object]
"""A record with a kind field identifying how the viewer should display it."""


class Group(TypedDict):
    """Locate one Circle's opening or final snapshot within a story."""

    key: str | None
    """The Circle's local key, or None for an unkeyed story."""

    state: int
    """Zero-based index into this story's states."""


class State(TypedDict):
    """The recorded facts for one Circle at a particular moment.

    Member IDs become string keys in JSON. A positive balance is the
    amount a member can collect. A negative balance is the amount owed.
    Amounts are in cents.
    """

    name: str
    members: dict[str, str]
    balances: dict[str, int]
    expenses: dict[str, _Record]
    definitions: list[_Record]
    payments: dict[str, _Record]
    suggestions: list[_Record]


class Step(TypedDict):
    """One attempted action or comparison and its observed outcome.

    The passed flag records whether the outcome matched the expectation.
    An expected rejection can pass while leaving the ledger unchanged.
    """

    location: _Record
    step: _Record
    observation: _Record
    focus_member_id: int | None
    """Member selected by the author on this attempt, if any."""

    commentary: str | None
    """The author's note, preserved separately from the reviewer's interpretation."""

    participants: dict[str, str]
    """Names from the declaration, including people outside the Circle in a rejected edit."""
    passed: bool
    before: int
    """Index of the Circle's snapshot immediately before the step."""

    after: int
    """Index after the step. Checks and rejected attempts reuse the before index."""


class Story(TypedDict):
    """The recorded execution of one story through its last step or first failure."""

    story_id: str
    title: str
    passed: bool
    initial: list[Group]
    steps: list[Step]
    final: list[Group]
    states: list[State]
    """Snapshots referenced by this story's initial groups, steps and final groups."""


def _record(value: object, names: dict[str, str] | None = None) -> _Record:
    """Tag Casebook dataclasses so checks and attempted edits keep their meaning."""
    if not is_dataclass(value) or isinstance(value, type):
        raise TypeError(f"Expected a Casebook record, received {type(value).__name__}.")
    return {"kind": type(value).__name__} | {
        field.name: _fact(getattr(value, field.name), names) for field in fields(value)
    }


def _fact(value: object, names: dict[str, str] | None = None) -> object:
    """Use cents and ISO dates. Keep names lost when a member becomes a map key.

    A rejected split can mention someone outside the Circle. That name belongs
    on the attempt's receipt and must never extend the Circle's membership.
    """
    match value:
        case Money():
            return value.cents
        case CalendarDate() | Instant():
            return value.value.isoformat()
        case Mapping():
            return _serialize_mapping(value, names)
        case tuple():
            return [_fact(item, names) for item in value]
        case _ if is_dataclass(value):
            return _record(value, names)
        case _:
            return value


def _serialize_mapping(
    value: Mapping[object, object], names: dict[str, str] | None
) -> dict[object, object]:
    result = {}
    for key, item in value.items():
        match key:
            case Member(id=member_id, name=name):
                key = str(member_id)
                if names is not None:
                    names[key] = name
        result[key] = _fact(item, names)
    return result


def _capture_state(snapshot: Snapshot) -> State:
    """Collect the facts for one snapshot. The ordered steps already describe its history."""
    return {
        "name": snapshot.name,
        "members": {str(member.id): member.name for member in snapshot.balances},
        "balances": {str(member.id): amount.cents for member, amount in snapshot.balances.items()},
        "expenses": {key: _record(expense) for key, expense in snapshot.expenses.items()},
        "definitions": [_record(definition) for definition in snapshot.definitions],
        "payments": {key: _record(payment) for key, payment in snapshot.payments.items()},
        "suggestions": [_record(transfer) for transfer in snapshot.suggestions],
    }


def capture(result: RunResult) -> Story:
    """Return a JSON-compatible record of an executed story.

    Preserve step order, observations, commentary and failed checks.
    Index snapshots by identity so separate Circles stay distinct even
    when all their recorded facts are equal.
    """
    states: list[State] = []
    indices: dict[int, int] = {}

    def index(snapshot: Snapshot) -> int:
        key = id(snapshot)
        if key not in indices:
            indices[key] = len(states)
            states.append(_capture_state(snapshot))
        return indices[key]

    def groups(items: Groups) -> list[Group]:
        return [{"key": key, "state": index(state)} for key, state in items.items()]

    def step_result(item: StepResult) -> Step:
        names: dict[str, str] = {}
        declaration = _record(item.step, names)
        match item:
            case AttemptResult(focus_member=member, commentary=commentary):
                observation = _record(item.observation)
            case CheckResult():
                member, commentary = None, None
                observation = {
                    "kind": "Comparison",
                    "expected": _fact(item.expected),
                    "actual": _fact(item.actual),
                }
            case _:
                assert_never(item)
        return {
            "location": _record(item.location),
            "step": declaration,
            "observation": observation,
            "participants": names,
            "focus_member_id": member.id if member else None,
            "commentary": commentary,
            "passed": item.passed,
            "before": index(item.before),
            "after": index(item.after),
        }

    return {
        "story_id": result.story_id,
        "title": result.title,
        "passed": result.passed,
        "initial": groups(result.initial),
        "steps": [step_result(item) for item in result.steps],
        "final": groups(result.final),
        "states": states,
    }
