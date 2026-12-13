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

from .evidence import Story

ASSETS = Path(__file__).resolve().parents[2] / ".agents" / "skills" / "tabacus-visualize" / "assets"
SCRIPT_ORDER = (
    "timeline.js",
    "changes.js",
    "checks.js",
    "views.js",
    "history.js",
    "summary.js",
    "viewer.js",
)
MAX_BYTES = 1_000_000  # Visualize's inline fragment limit.


@dataclass(frozen=True, kw_only=True)
class Interpretation:
    """Optional editorial context for one event. All three strings are plain text.

    The viewer inserts a comparison from the two snapshots between the
    explanation and the takeaway. A link can lead to a contrasting case.
    """

    question: str
    explanation: str
    takeaway: str
    compare_to: str | None = None

    def __post_init__(self) -> None:
        if not all(text.strip() for text in (self.question, self.explanation, self.takeaway)):
            raise ValueError("An interpretation needs a question, explanation and takeaway.")


@dataclass(frozen=True, kw_only=True)
class Focus:
    """Where a case opens. Event numbers count attempted actions within one Circle.

    Setup actions and rejected attempts each count once. Checks on an existing
    snapshot do not advance the cursor. Member IDs belong to this Circle alone.
    """

    event: int
    member_id: int
    group_key: str | None = None
    interpretation: Interpretation | None = None

    def validate(self, story: Story, ids: set[str]) -> None:
        """Catch stale review notes before silently pointing at an unrelated member or case."""
        name = story["story_id"]
        group = next((item for item in story["initial"] if item["key"] == self.group_key), None)
        if group is None:
            raise ValueError(f"{name} has no Circle with key {self.group_key!r}.")
        if str(self.member_id) not in story["states"][group["state"]]["members"]:
            raise ValueError(f"{name} has no member {self.member_id} in this Circle.")
        count = sum(
            step["location"]["group_key"] == self.group_key
            and step["observation"]["kind"] != "Comparison"
            for step in story["steps"]
        )
        if type(self.event) is not int or not 1 <= self.event <= count:
            raise ValueError(f"{name} has no event {self.event} in this Circle.")
        if self.interpretation is not None:
            target = self.interpretation.compare_to
            if target is not None and target not in ids - {name}:
                raise ValueError(f"{name} must link to a different case in this viewer.")


def _asset(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8").rstrip()


def render(
    source: str,
    stories: Sequence[Story],
    *,
    labels: tuple[str, ...] = (),
    title: str | None = None,
    focus: Mapping[str, Focus] | None = None,
) -> str:
    """Assemble captured runs once, keeping editorial guidance separate from evidence.

    Labels follow menu order. A focus is keyed by story ID so reordering the
    menu cannot move a note to another case. Without guidance the viewer shows
    a factual comparison and never supplies an AI interpretation.
    """
    if not stories:
        raise ValueError("The viewer needs at least one replay.")
    if any(not story["initial"] for story in stories):
        raise ValueError("Each replay needs a starting Circle.")
    if title is not None and not title.strip():
        raise ValueError("Supply a nonempty title or omit it to use the story title.")
    if labels and (len(labels) != len(stories) or any(not label.strip() for label in labels)):
        raise ValueError("Supply one nonempty label per replay, or omit all labels.")
    # Saved selections and the variation picker both address stories by ID.
    ids = {story["story_id"] for story in stories}
    if len(ids) != len(stories) or any(not key.strip() for key in ids):
        raise ValueError("Give each variation a distinct Casebook story ID.")

    guidance = focus or {}
    if unknown := guidance.keys() - ids:
        raise ValueError(f"Unknown focus case(s): {sorted(unknown)}.")
    for story in stories:
        if point := guidance.get(story["story_id"]):
            point.validate(story, ids)

    payload = {
        "source": source,
        "title": title,
        "labels": labels,
        "stories": stories,
        "focus": {key: asdict(point) for key, point in guidance.items()},
    }
    data = json.dumps(payload, ensure_ascii=False, indent=2)
    script = "\n\n".join(_asset(name) for name in SCRIPT_ORDER)
    # Insert data last so even literal template markers in a member name stay text.
    fragment = (
        _asset("viewer.html")
        .replace("/* styles */", indent(_asset("viewer.css"), "    "))
        .replace("/* scripts */", indent(script, "      "))
        .replace("<!-- evidence -->", escape(data, quote=False))
    )
    if len(fragment.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Replay exceeds the inline limit. Select fewer stories with render().")
    return fragment
