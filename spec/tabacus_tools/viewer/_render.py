"""Assemble a self-contained replay for the Visualize host.

Only repository assets become executable code. Story text, variation labels
and the captured ledger all travel through one inert, HTML-escaped JSON block.
"""

import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from html import escape
from pathlib import Path
from textwrap import indent
from typing import TYPE_CHECKING

from casebook.results import Comparison, RunResult, StepResult

from ._serialize import capture

if TYPE_CHECKING:
    from ..research import Finding

ASSETS = Path(__file__).with_name("assets")
MAX_BYTES = 1_000_000  # Visualize's inline fragment limit.


@dataclass(frozen=True, kw_only=True)
class Interpretation:
    """Explain one review focus using its recorded outcome.

    Supply the question, explanation and takeaway as plain text. The viewer
    adds a comparison from the recorded snapshots. Set compare_to to another
    story ID in the same walkthrough to link directly to its focus.
    """

    question: str
    explanation: str
    takeaway: str
    compare_to: str | None = None

    def __post_init__(self) -> None:
        if not all(text.strip() for text in (self.question, self.explanation, self.takeaway)):
            raise ValueError("An interpretation needs a question, explanation and takeaway.")


def _events(result: RunResult, group_key: str | None) -> list[StepResult]:
    """List attempted actions in one Circle, including setup and rejection trials."""
    if group_key not in result.initial:
        raise ValueError(f"{result.story_id} has no Circle with key {group_key!r}.")
    return [
        s
        for s in result.steps
        if s.location.group_key == group_key and not isinstance(s.observation, Comparison)
    ]


def _event_number(result: RunResult, step: StepResult) -> int:
    """Translate an executed attempt into this replay's local timeline position."""
    for number, event in enumerate(_events(result, step.location.group_key), 1):
        if event is step:
            return number
    raise ValueError(f"Expected an attempted action from {result.story_id}.")


@dataclass(frozen=True, kw_only=True)
class Focus:
    """Mark one event for review and explain its effect on the selected member.

    Count attempted actions from one within the selected Circle, including
    fixture actions and rejected attempts. Checks on existing balances or
    receipts stay with the preceding action. After two setup actions and
    three balance checks, the next payment is event three.

    Use group_key for a named Circle. Its member IDs are local to that Circle.
    A failed run opens at the failure even when a focus was supplied.
    """

    event: int
    member_id: int
    interpretation: Interpretation
    group_key: str | None = None

    def _validate_position(self, result: RunResult) -> None:
        """Check coordinates supplied by the caller. Casebook checks authored focus."""
        actions = _events(result, self.group_key)
        members = result.initial[self.group_key].balances
        if type(self.member_id) is not int or not any(m.id == self.member_id for m in members):
            raise ValueError(f"{result.story_id} has no member {self.member_id} in this Circle.")
        if type(self.event) is not int or not 1 <= self.event <= len(actions):
            raise ValueError(f"{result.story_id} has no event {self.event} in this Circle.")


def _validate(
    runs: Sequence[RunResult],
    source: str | None,
    labels: tuple[str, ...],
    title: str | None,
    focus: Mapping[str, Focus],
) -> None:
    """Check the selection and all editorial links before capturing any snapshots."""
    if not runs:
        raise ValueError("The viewer needs at least one replay.")
    if source is not None and not source.strip():
        raise ValueError("Supply a nonempty source or omit it to use the story IDs.")
    if any(not result.initial for result in runs):
        raise ValueError("Each replay needs a starting Circle.")
    if title is not None and not title.strip():
        raise ValueError("Supply a nonempty title or omit it to use the story title.")
    if labels and (len(labels) != len(runs) or any(not label.strip() for label in labels)):
        raise ValueError("Supply one nonempty label per replay, or omit all labels.")

    ids = {result.story_id for result in runs}
    if len(ids) != len(runs) or any(not key.strip() for key in ids):
        raise ValueError("Give each variation a distinct Casebook story ID.")

    if unknown := focus.keys() - ids:
        raise ValueError(f"Unknown focus case(s): {sorted(unknown)}.")
    for name, point in focus.items():
        if not isinstance(point.interpretation, Interpretation):
            raise TypeError(f"{name} needs an interpretation for its review focus.")
        target = point.interpretation.compare_to
        if target is not None and (target == name or target not in ids):
            raise ValueError(f"{name} must link to a different case in this viewer.")


def _source_id(runs: Sequence[RunResult]) -> str:
    """Keep a single story's ID intact and preserve order for a comparison."""
    if len(runs) == 1:
        return runs[0].story_id
    return json.dumps([result.story_id for result in runs])


def _asset(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8").rstrip()


def _assemble_html(payload: dict[str, object]) -> str:
    """Embed the evidence as inert data and keep the fragment within the host's byte limit."""
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    script_names = json.loads(_asset("scripts.json"))
    scripts = "\n\n".join(_asset(name) for name in script_names)
    # Insert data last so even literal template markers in a member name stay text.
    fragment = (
        _asset("viewer.html")
        .replace("/* styles */", indent(_asset("viewer.css"), "    "))
        .replace("/* scripts */", indent(scripts, "      "))
        .replace("<!-- evidence -->", escape(data, quote=False))
    )
    if len(fragment.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Replay exceeds the inline limit. Select fewer stories with render().")
    return fragment


def render(
    runs: Sequence[RunResult],
    *,
    source: str | None = None,
    labels: tuple[str, ...] = (),
    title: str | None = None,
    focus: Mapping[str, Focus] | None = None,
    interpretations: Mapping[str, Interpretation] | None = None,
) -> str:
    """Build a self-contained HTML fragment from already executed Casebook runs.

    Supply one or more runs with distinct story IDs. Labels follow the order
    of the runs. Supply one interpretation per successful story with a
    Casebook focus. Use focus only for a custom walkthrough of an unmarked
    story. Both mappings use story IDs so reordering keeps notes with cases.

    The source identifies the walkthrough for saved selections. A number
    such as "002" also appears in the header. By default, the ordered story
    IDs identify the walkthrough.
    """
    guidance = dict(focus or {})
    notes = dict(interpretations or {})
    for result in runs:
        name = result.story_id
        step = result.focus
        if step is None or not result.passed:
            if name in guidance:
                guidance[name]._validate_position(result)
            continue
        if name in guidance:
            raise ValueError(f"{name} already has a Casebook focus. Supply an interpretation.")
        event = _event_number(result, step)
        if name not in notes:
            raise ValueError(f"Missing interpretation for {name} at event {event}.")
        assert step.focus_member is not None
        guidance[name] = Focus(
            group_key=step.location.group_key,
            event=event,
            member_id=step.focus_member.id,
            interpretation=notes.pop(name),
        )
    if notes:
        raise ValueError(f"Interpretations without a review focus: {sorted(notes)}.")
    _validate(runs, source, labels, title, guidance)
    payload: dict[str, object] = {
        "source": source or _source_id(runs),
        "title": title,
        "labels": labels,
        "stories": [capture(result) for result in runs],
        "focus": {key: asdict(point) for key, point in guidance.items()},
    }
    return _assemble_html(payload)


def render_finding(
    item: Finding,
    runs: Sequence[RunResult],
    *,
    interpretations: Mapping[str, Interpretation] | None = None,
) -> str:
    """Show the example and control at their Casebook focus, or show failures first."""
    source = item.reference
    selected = item.for_review(runs)
    if not selected[0].passed:
        return render(selected, source=source, title=item.title)
    return render(
        selected,
        source=source,
        title=item.title,
        labels=("Example", "Control")[: len(selected)],
        interpretations=interpretations,
    )
