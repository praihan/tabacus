"""Project Casebook runs into the viewer's JSON vocabulary.

Snapshot indices and member IDs are local to a story and a Circle respectively.
Keep the original action and check vocabulary so a viewer can inspect both
sides of a failed expectation without consulting a live ledger.
"""

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from typing import TypedDict

from casebook import Money
from casebook.declaration.vocabulary import Member
from casebook.results import Groups, RunResult, Snapshot, StepResult
from tabacus_rules.dates import CalendarDate, Instant


class Group(TypedDict):
    key: str | None
    state: int


class State(TypedDict):
    name: str
    members: dict[str, str]
    balances: object
    expenses: object
    definitions: object
    payments: object
    suggestions: object


class Step(TypedDict):
    location: dict[str, object]
    step: dict[str, object]
    observation: dict[str, object]
    participants: dict[str, str]
    passed: bool
    before: int
    after: int


class Story(TypedDict):
    story_id: str
    title: str
    description: str | None
    passed: bool
    initial: list[Group]
    steps: list[Step]
    final: list[Group]
    states: list[State]


def _record(value: object, names: dict[str, str] | None = None) -> dict[str, object]:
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
    if isinstance(value, Money):
        return value.cents
    if isinstance(value, (CalendarDate, Instant)):
        return value.value.isoformat()
    if isinstance(value, Mapping):
        result = {}
        for key, amount in value.items():
            if isinstance(key, Member):
                if names is not None:
                    names[str(key.id)] = key.name
                key = str(key.id)
            result[key] = _fact(amount, names)
        return result
    if isinstance(value, tuple):
        return [_fact(item, names) for item in value]
    if is_dataclass(value):
        return _record(value, names)
    return value


def capture(result: RunResult) -> Story:
    """Reference each snapshot once. The ordered steps already contain the edit history."""
    states: list[State] = []
    indices: dict[int, int] = {}

    def index(state: Snapshot) -> int:
        if id(state) not in indices:
            indices[id(state)] = len(states)
            states.append(
                {
                    "name": state.name,
                    "members": {str(m.id): m.name for m in state.balances},
                    "balances": _fact(state.balances),
                    "expenses": _fact(state.expenses),
                    "definitions": _fact(state.definitions),
                    "payments": _fact(state.payments),
                    "suggestions": _fact(state.suggestions),
                }
            )
        return indices[id(state)]

    def groups(items: Groups) -> list[Group]:
        return [{"key": key, "state": index(state)} for key, state in items.items()]

    def step_result(item: StepResult) -> Step:
        names: dict[str, str] = {}
        declaration = _record(item.step, names)
        return {
            "location": _record(item.location),
            "step": declaration,
            "observation": _record(item.observation),
            "participants": names,
            "passed": item.passed,
            "before": index(item.before),
            "after": index(item.after),
        }

    return {
        "story_id": result.story_id,
        "title": result.title,
        "description": result.description,
        "passed": result.passed,
        "initial": groups(result.initial),
        "steps": [step_result(item) for item in result.steps],
        "final": groups(result.final),
        "states": states,
    }
