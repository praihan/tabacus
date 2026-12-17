"""Build a self-contained HTML walkthrough from recorded Casebook results.

The viewer preserves the author's marked attempt with or without a
reviewer's interpretation. Only repository assets become executable code.
Story text, member names and ledger facts travel in an escaped JSON block.
"""

import json
from collections import Counter
from dataclasses import KW_ONLY, asdict, dataclass
from hashlib import sha256
from html import escape
from pathlib import Path
from textwrap import indent
from typing import assert_never

from casebook.declaration.vocabulary import Member
from casebook.results import AttemptResult, RunResult

from ..research import FailedCases, ReviewCases, Verification
from ._chapters import Narrative
from ._serialize import capture

ASSETS = Path(__file__).with_name("assets")
MAX_BYTES = 1_000_000  # Visualize's inline fragment limit.


@dataclass(frozen=True, kw_only=True)
class Interpretation:
    """Explain the significance of one recorded moment for a member.

    Supply nonempty plain text for the question, explanation and takeaway.
    The viewer compares the recorded snapshots. A new interpretation
    preserves the Casebook commentary and amounts.
    """

    question: str
    """The question this moment helps answer."""

    explanation: str
    """How the recorded outcome follows from the applicable rules."""

    takeaway: str
    """The practical implication for the member."""

    def __post_init__(self) -> None:
        if not all(text.strip() for text in (self.question, self.explanation, self.takeaway)):
            raise ValueError("An interpretation needs a question, explanation and takeaway.")


@dataclass(frozen=True, kw_only=True)
class Focus:
    """Choose a recorded attempt and member for an unmarked case or a chapter.

    Choose an attempt from run.attempts. The viewer derives the
    Circle and timeline position, including setup and rejected attempts.
    A comparison attaches to an attempt and cannot itself be selected.
    """

    step: AttemptResult
    member: Member
    """A member of the Circle where the attempt took place."""

    def __post_init__(self) -> None:
        if self.member not in self.step.before.balances:
            raise ValueError(f"{self.member.name} does not belong to {self.step.before.name}.")


@dataclass(frozen=True, kw_only=True)
class Guide:
    """Customize how a recorded story is presented.

    Omit focus to use the author's mark. Supply a temporary Focus only for
    an unmarked story. Interpretations and comparison links are independent.
    A link targets the exact run, even when two runs share a story ID.
    """

    interpretation: Interpretation | None = None
    focus: Focus | None = None
    compare_to: RunResult | None = None


@dataclass(frozen=True)
class Case:
    """Present a recorded run with an optional label and review guidance.

    A passing story opens at the author's focus or, if unmarked, at the
    ending. A Guide can supply a temporary focus for an unmarked story.
    A failed story always opens at the failure without guidance.
    """

    run: RunResult
    _: KW_ONLY
    label: str | None = None
    """Menu text for this case. Defaults to the story title."""

    guide: Guide | None = None

    def __post_init__(self) -> None:
        if not self.run.story_id.strip() or not self.run.initial:
            raise ValueError("Each run needs a story ID and a starting Circle.")
        if self.label is not None and not self.label.strip():
            raise ValueError("Supply a nonempty label or omit it to use the story title.")
        if not self.run.passed or self.guide is None:
            return
        name = self.run.story_id
        match self.run.focus, self.guide.focus:
            case None, None:
                if self.guide.interpretation is not None or self.guide.compare_to is not None:
                    raise ValueError(f"{name} needs a focus for an interpretation or comparison.")
            case None, point:
                self._position(point)
            case _, Focus():
                raise ValueError(f"{name} already has a Casebook focus.")
        if self.guide.compare_to is self.run:
            raise ValueError(f"{name} cannot link to itself.")

    def _position(self, at: Focus | None = None) -> tuple[AttemptResult, int, Member]:
        """Locate the chapter or default focus on this execution's Circle timeline."""
        point = at or (self.guide.focus if self.guide else None)
        step = point.step if point else self.run.focus
        if step is None:
            raise ValueError(f"{self.run.story_id} has no focus. Supply a Focus for this chapter.")
        member = point.member if point else step.focus_member
        assert member is not None
        group = step.location.group_key
        event = 0
        for current in self.run.attempts:
            if current.location.group_key != group:
                continue
            event += 1
            if current is step:
                # Names and local IDs in bookmarks must come from the captured Circle.
                person = next(m for m in current.before.balances if m == member)
                return current, event, person
        raise ValueError(f"Choose an attempt from this execution of {self.run.story_id}.")

    def _serialize_focus(self, keys: dict[int, str]) -> dict[str, object] | None:
        """Keep the opening position even when the viewer has no notes to show."""
        guide = self.guide or Guide()
        if not self.run.passed or (self.run.focus is None and guide.focus is None):
            return None
        step, event, member = self._position()
        target = None
        if guide.compare_to is not None:
            target = keys.get(id(guide.compare_to))
            if target is None:
                raise ValueError(f"{self.run.story_id} must link to a run in this walkthrough.")

        return {
            "group_key": step.location.group_key,
            "event": event,
            "member_id": member.id,
            "interpretation": asdict(guide.interpretation) if guide.interpretation else None,
            "compare_to": target,
        }


def _case_keys(cases: tuple[Case, ...]) -> dict[int, str]:
    """Resolve links by object identity. Only deterministic keys reach the browser."""
    shared_ids = len({case.run.story_id for case in cases}) < len(cases)
    occurrences: Counter[tuple[str, str]] = Counter()
    by_run = {}
    for case in cases:
        key = case.run.story_id
        if shared_ids:
            # Distinct labels keep bookmarks stable across menu changes.
            # Only identical ID/label pairs depend on their relative order.
            pair = (key, case.label or case.run.title)
            occurrences[pair] += 1
            key = json.dumps((*pair, occurrences[pair]))
        by_run[id(case.run)] = key
    if len(by_run) != len(cases):
        raise ValueError("Include each recorded run only once in a walkthrough.")
    return by_run


def _asset(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8").rstrip()


def _assemble_html(payload: dict[str, object]) -> str:
    """Embed the evidence as inert data and keep the fragment within the host's byte limit."""
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    script_names = json.loads(_asset("scripts.json"))
    styles = _asset("viewer.css")
    chapters = ""
    if "narrative" in payload:
        # A finding name can be reused. Resume only with the same evidence and text.
        version = sha256(data.encode("utf-8")).hexdigest()
        chapters = _asset("chapters.html").replace("<!-- version -->", version)
        styles += "\n" + _asset("chapters.css")
        script_names.append("chapters.js")
    scripts = "\n\n".join(_asset(name) for name in script_names)
    # Insert data last so even literal template markers in a member name stay text.
    fragment = (
        _asset("viewer.html")
        .replace("<!-- chapters -->", chapters)
        .replace("/* styles */", indent(styles, "    "))
        .replace("/* scripts */", indent(scripts, "      "))
        .replace("<!-- evidence -->", escape(data, quote=False))
    )
    if len(fragment.encode("utf-8")) > MAX_BYTES:
        raise ValueError("Replay exceeds the inline limit. Select fewer stories with render().")
    return fragment


def render(
    *stories: RunResult | Case,
    source: str | None = None,
    title: str | None = None,
    narrative: Narrative | None = None,
) -> str:
    """Return a self-contained HTML fragment in the supplied case order.

    Pass runs directly to preserve their focus. Use Case for a label and Guide for an
    interpretation, temporary focus or comparison. Each run can appear once. Runs
    from different findings may share local story IDs. Optional chapters
    refer to those exact runs. Failed runs bypass the chapter reader.

    >>> from tabacus_tools import replay
    >>> runs = replay.run_scenarios("payments.partial_rent")
    >>> html = render(*runs)

    The source identifies the walkthrough when restoring a saved selection.
    It defaults to the ordered case IDs. Give runs with the same local ID
    distinct labels to keep their bookmarks stable under a shared source.
    The viewer reserves the finding/ prefix for named finding walkthroughs.
    A fragment over the host's 1,000,000-byte UTF-8 limit raises ValueError.
    """
    if not stories:
        raise ValueError("The viewer needs at least one replay.")
    if source is not None and not source.strip():
        raise ValueError("Supply a nonempty source or omit it to use the story IDs.")
    if title is not None and not title.strip():
        raise ValueError("Supply a nonempty title or omit it to use the story title.")

    cases = tuple(story if isinstance(story, Case) else Case(story) for story in stories)
    keys = _case_keys(cases)
    if source is None:
        ids = list(keys.values())
        source = ids[0] if len(ids) == 1 else json.dumps(ids)

    payload: dict[str, object] = {"source": source, "title": title}
    if narrative is not None and all(case.run.passed for case in cases):
        payload["narrative"] = narrative._prepare(cases, keys)
    payload["stories"] = [
        {
            **capture(case.run),
            "case_id": keys[id(case.run)],
            "label": case.label or case.run.title,
            "focus": case._serialize_focus(keys),
        }
        for case in cases
    ]
    return _assemble_html(payload)


def render_finding(
    checked: Verification,
    *,
    example: Interpretation | None = None,
    control: Interpretation | None = None,
    narrative: Narrative | None = None,
) -> str:
    """Present a verified finding without rerunning its stories.

    Interpretations for the example and control are optional. The viewer
    labels and links the pair in both directions even without interpretations.
    A single example has no comparison link. The finding name identifies
    the walkthrough across revisions, including while work is in progress.

    Blockers raise ValueError. Reproducible failures appear on their own
    without interpretations or chapters. Use checked.for_review().runs
    for any narrative destinations.
    """
    item = checked.finding
    source = f"finding/{item.name}"

    def guided(
        run: RunResult, label: str, note: Interpretation | None, other: RunResult | None
    ) -> Case:
        return Case(run, label=label, guide=Guide(interpretation=note, compare_to=other))

    selected = checked.for_review()
    match selected:
        case FailedCases(runs):
            return render(*runs, source=source, title=item.title)
        case ReviewCases(first, second):
            if second is None and control is not None:
                raise ValueError(f"Finding {item.name} has no control.")
            cases = [guided(first, "Example", example, second)]
            if second is not None:
                cases.append(guided(second, "Control", control, first))
            return render(*cases, source=source, title=item.title, narrative=narrative)
        case _:
            assert_never(selected)
