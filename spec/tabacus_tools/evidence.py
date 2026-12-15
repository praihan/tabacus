"""Project existing Casebook results for comparison, verification and display.

Each story owns its snapshots. Each Circle owns its member IDs. Keeping
the original step and its observation together lets the viewer explain
a failed expectation without running the ledger again.
"""

from collections.abc import Mapping, Sequence
from dataclasses import fields, is_dataclass
from typing import TypedDict

from casebook import Money
from casebook.declaration.vocabulary import Member
from casebook.results import Comparison, Groups, RunResult, Snapshot, StepResult
from tabacus_rules.dates import CalendarDate, Instant

from .research import Finding


def events(result: RunResult, group_key: str | None) -> list[StepResult]:
    """List attempted actions in one Circle, including setup and rejection trials."""
    if group_key not in result.initial:
        raise ValueError(f"{result.story_id} has no Circle with key {group_key!r}.")
    return [
        s
        for s in result.steps
        if s.location.group_key == group_key and not isinstance(s.observation, Comparison)
    ]


def focus_step(result: RunResult, group_key: str | None, event: int, member_id: int) -> StepResult:
    """Resolve a one-based event for a founding member in this Circle."""
    actions = events(result, group_key)
    if type(member_id) is not int or not any(
        m.id == member_id for m in result.initial[group_key].balances
    ):
        raise ValueError(f"{result.story_id} has no member {member_id} in this Circle.")
    if type(event) is not int or not 1 <= event <= len(actions):
        raise ValueError(f"{result.story_id} has no event {event} in this Circle.")
    return actions[event - 1]


def event_number(result: RunResult, step: StepResult) -> int:
    """Translate an executed attempt into this replay's local timeline position."""
    for number, event in enumerate(events(result, step.location.group_key), 1):
        if event is step:
            return number
    raise ValueError(f"Expected an attempted action from {result.story_id}.")


def at_focus(result: RunResult) -> Groups:
    """Return every Circle as it stood immediately after the marked attempt."""
    focus = result.focus
    states = dict(result.initial)
    for step in result.steps:
        states[step.location.group_key] = step.after
        if step is focus:
            return frozendict(states)
    raise ValueError(f"{result.story_id} did not reach a focus.")


def select(item: Finding, runs: Sequence[RunResult]) -> list[RunResult]:
    """Select the example and control. Losing a focus must never select the ending."""
    by_id = {r.story_id: r for r in runs}
    selected = []
    for story_id in (item.example, item.control):
        if story_id is None:
            continue
        if story_id not in by_id:
            raise ValueError(f"Unknown case {story_id!r} for {item.number:03d}.")
        result = by_id[story_id]
        if result.passed and result.focus is None:
            raise ValueError(f"{story_id} needs a focus for finding {item.number:03d}.")
        selected.append(result)
    return selected


type _Record = dict[str, object]
"""A Casebook record with a kind field identifying its original dataclass."""


class Group(TypedDict):
    """Identify a Circle and its starting or ending snapshot within one story."""

    key: str | None
    state: int


class State(TypedDict):
    """The facts visible at one point in a Circle's history.

    Member IDs become string keys in JSON. Balances are signed integer cents.
    """

    name: str
    members: dict[str, str]
    balances: dict[str, int]
    expenses: dict[str, _Record]
    definitions: list[_Record]
    payments: dict[str, _Record]
    suggestions: list[_Record]


class Step(TypedDict):
    """Link a declaration and its observation to the snapshots before and after it."""

    location: _Record
    step: _Record
    observation: _Record
    focus_member_id: int | None
    commentary: str | None
    participants: dict[str, str]
    """Names from the declaration, including people outside the Circle in a rejected edit."""
    passed: bool
    before: int
    after: int


class Story(TypedDict):
    """Carry a complete replay, including failed checks, in execution order."""

    story_id: str
    title: str
    passed: bool
    initial: list[Group]
    steps: list[Step]
    final: list[Group]
    states: list[State]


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
    if isinstance(value, Money):
        return value.cents
    if isinstance(value, (CalendarDate, Instant)):
        return value.value.isoformat()
    if isinstance(value, Mapping):
        result = {}
        for key, item in value.items():
            if isinstance(key, Member):
                if names is not None:
                    names[str(key.id)] = key.name
                key = str(key.id)
            result[key] = _fact(item, names)
        return result
    if isinstance(value, tuple):
        return [_fact(item, names) for item in value]
    if is_dataclass(value):
        return _record(value, names)
    return value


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
    """Store each snapshot once and refer to it by index throughout the replay.

    Casebook reuses the same snapshot when a check or rejected attempt leaves
    a Circle unchanged. Indexing by identity preserves that relationship and
    keeps independent Circles separate even when all their facts are equal.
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
        return {
            "location": _record(item.location),
            "step": declaration,
            "observation": _record(item.observation),
            "participants": names,
            "focus_member_id": item.focus_member.id if item.focus_member else None,
            "commentary": item.commentary,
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
