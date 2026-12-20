"""Describe how a walkthrough presents recorded Casebook executions.

    Walkthrough
    ├── Cases         Executions available in replay
    │   └── Case      One run, optional focus, note and comparison
    └── Narrative     Optional guided story
        └── Chapters  Authored narration and illustrations from those runs

The author chooses the reading order independently of the case menu.
Several chapters can revisit one execution or inspect the same event
from different perspectives.

    Casebook focus    Event and member marked by the scenario author
    Case.at           Opening focus for an unmarked execution
    Chapter.at        Inspection destination for one chapter only

A chapter defaults to the case's focus. Choosing a different event for
that chapter leaves the case's opening destination and evidence intact.
See _timeline.py for how the viewer resolves each focus.
"""

from dataclasses import KW_ONLY, dataclass
from typing import Literal, get_args

from casebook import Member
from casebook.results import AttemptResult, RunResult


def _optional_text(value: str | None, field: str) -> None:
    if value is not None and not value.strip():
        raise ValueError(f"Supply a nonempty {field} or omit it.")


@dataclass(frozen=True)
class Focus:
    """Select an original attempt from run.attempts and a member of its Circle.

    Fixture actions and rejected edits qualify. Checks have no event.
    The member can be anyone in the Circle, including someone whose
    suggested payment changed because of another member's action.
    """

    step: AttemptResult
    """The exact attempt from the execution being presented."""

    _: KW_ONLY

    member: Member
    """The member whose ledger should open at this event."""

    def __post_init__(self) -> None:
        if self.member not in self.step.before.balances:
            raise ValueError(f"{self.member.name} does not belong to {self.step.before.name}.")


@dataclass(frozen=True)
class Case:
    """Configure one execution in the replay's case menu.

    A passing case needs a focus for a note or comparison link. Without
    a focus it opens at the end in group view. A failed case opens at
    the discrepancy and omits notes and comparison links.
    """

    run: RunResult
    """Original execution. Each execution may appear once per walkthrough."""

    _: KW_ONLY

    label: str | None = None
    """Case menu label. Defaults to the recorded story title."""

    at: Focus | None = None
    """Choose an opening destination when Casebook supplied no focus."""

    note: str | None = None
    """AI interpretation at the review focus, separate from Casebook commentary."""

    compare_to: RunResult | None = None
    """Link to another execution included in this walkthrough.

    Supply the original RunResult. A story ID alone cannot distinguish
    independent executions of the same story.
    """

    def __post_init__(self) -> None:
        if not self.run.story_id.strip() or not self.run.initial:
            raise ValueError("Each run needs a story ID and a starting Circle.")
        _optional_text(self.label, "label")
        _optional_text(self.note, "note")
        if not self.run.passed:
            return
        name = self.run.story_id
        if self.at and self.run.focus:
            raise ValueError(f"{name} already has a Casebook focus.")
        if not (self.at or self.run.focus) and (self.note or self.compare_to):
            raise ValueError(f"{name} needs a focus for a note or comparison.")
        if self.compare_to is self.run:
            raise ValueError(f"{name} cannot link to itself.")


type _ReplayView = Literal["account", "plan", "plan-change", "members", "payments"]
type _ChapterKind = Literal["chapter", "comparison", "assessment"]


@dataclass(frozen=True)
class Chapter:
    """Pair narration with an illustration of one recorded event.

    Inspect replay opens that event from the selected member's perspective.
    """

    run: RunResult
    """Original execution containing the evidence for this chapter."""

    _: KW_ONLY

    title: str
    """Heading displayed above the narration."""

    narration: str
    """The author's explanation of what happened and why it matters."""

    at: Focus | None = None
    """Override the inspection destination for this chapter only.

    Omit to use the case's review focus. Supply a destination when
    the case has no focus.
    """

    kind: _ChapterKind = "chapter"
    """Choose the chapter's role in the story.

        chapter       Numbered part of the walkthrough.
        comparison    An alternative outcome or variation.
        assessment    The storyteller's interpretation.

    All kinds appear in the order supplied by the author.
    """

    label: str | None = None
    """Navigation label. Defaults to the chapter title, Compare or Assessment by kind."""

    caption: str | None = None
    """Optional takeaway shown in the story and expandable in replay."""

    caption_label: str | None = None
    """Label for expanding the caption in replay. Defaults to Story note."""

    visual: _ReplayView = "account"
    """Choose which recorded facts illustrate the chapter.

        account       Member's account before and after the event.
        plan          Current suggested payments across the Circle.
        plan-change   Suggested payments before and after, by sender.
        members       Balances and account details for every member.
        payments      Recorded payments and current member balances.

    The visual affects the chapter illustration. The inspection
    destination remains the same.
    """

    def __post_init__(self) -> None:
        if not self.title.strip() or not self.narration.strip():
            raise ValueError("Give each chapter a title and narration.")
        if self.kind not in get_args(_ChapterKind.__value__):
            raise ValueError("Choose chapter, comparison or assessment as the chapter kind.")
        _optional_text(self.label, "chapter label")
        _optional_text(self.caption, "caption")
        _optional_text(self.caption_label, "caption label")
        if self.caption_label is not None and self.caption is None:
            raise ValueError("A caption label requires a caption.")
        views = get_args(_ReplayView.__value__)
        if self.visual not in views:
            raise ValueError("Choose a supported chapter view.")


@dataclass(frozen=True, kw_only=True)
class Narrative:
    """A guided story with at least one chapter in the author's reading order.

    The viewer omits the chapter reader if any selected execution failed.
    """

    chapters: tuple[Chapter, ...]

    headline: str | None = None
    """Override the replay title in the chapter reader. If neither is set, use the first story."""

    def __post_init__(self) -> None:
        if not self.chapters:
            raise ValueError("Supply at least one chapter.")
        _optional_text(self.headline, "headline")
