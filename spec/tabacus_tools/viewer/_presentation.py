"""Author-facing choices for presenting an execution independently of rendering."""

from dataclasses import KW_ONLY, dataclass
from typing import Literal, get_args

from casebook import Member
from casebook.results import AttemptResult, RunResult


def _optional_text(value: str | None, field: str) -> None:
    if value is not None and not value.strip():
        raise ValueError(f"Supply a nonempty {field} or omit it.")


@dataclass(frozen=True)
class Focus:
    """Choose a recorded attempt and member for an unmarked case or a chapter.

    Choose an attempt from run.attempts. The viewer derives the
    Circle and timeline position, including setup and rejected attempts.
    A comparison attaches to an attempt and cannot itself be selected.
    """

    step: AttemptResult
    _: KW_ONLY
    member: Member
    """A member of the Circle where the attempt took place."""

    def __post_init__(self) -> None:
        if self.member not in self.step.before.balances:
            raise ValueError(f"{self.member.name} does not belong to {self.step.before.name}.")


@dataclass(frozen=True)
class Case:
    """Customize the presentation of one recorded run.

    A passing story opens at the author's focus or, if unmarked, at the
    ending. A failed story always opens at the failure without guidance.
    """

    run: RunResult
    _: KW_ONLY
    label: str | None = None
    """Menu text for this case. Defaults to the story title."""

    at: Focus | None = None
    """Choose an opening moment for an unmarked story without changing the run."""

    note: str | None = None
    """Optional AI explanation at the review focus in a direct replay."""

    compare_to: RunResult | None = None
    """Link the focus to this exact run in the walkthrough, even when story IDs match."""

    def __post_init__(self) -> None:
        if not self.run.story_id.strip() or not self.run.initial:
            raise ValueError("Each run needs a story ID and a starting Circle.")
        _optional_text(self.label, "label")
        _optional_text(self.note, "note")
        if not self.run.passed:
            return
        name = self.run.story_id
        if self.at is not None:
            if self.run.focus is not None:
                raise ValueError(f"{name} already has a Casebook focus.")
            if not any(attempt is self.at.step for attempt in self.run.attempts):
                raise ValueError(f"Choose an attempt from this execution of {name}.")
        elif self.run.focus is None and (self.note is not None or self.compare_to is not None):
            raise ValueError(f"{name} needs a focus for a note or comparison.")
        if self.compare_to is self.run:
            raise ValueError(f"{name} cannot link to itself.")


type _ReplayView = Literal["account", "plan", "plan-change", "members", "payments"]
type _ChapterKind = Literal["chapter", "comparison", "assessment"]


@dataclass(frozen=True)
class Receipt:
    """Compare a recorded expense with a known bill for the same Circle.

    Use only when the story independently establishes the actual charge and
    who paid. Point to a matching snapshot in a selected run. The reference
    defaults to its review focus and never changes where Inspect opens.
    """

    reference: RunResult
    _: KW_ONLY
    expense: str
    at: Focus | None = None

    def __post_init__(self) -> None:
        if not self.expense.strip():
            raise ValueError("Supply the expense ID for the receipt.")


@dataclass(frozen=True)
class Chapter:
    """Tell one part of a story from a member's perspective.

    Omit at to follow the case's review focus. A supporting Focus changes
    only this chapter's destination, even in a case with an authored focus.
    """

    run: RunResult
    _: KW_ONLY
    title: str
    narration: str
    at: Focus | None = None
    kind: _ChapterKind = "chapter"
    """Only regular chapters are numbered. All kinds appear in the supplied order."""

    label: str | None = None
    """Navigation label. Defaults to the chapter title, Compare or Assessment by kind."""

    caption: str | None = None
    """Optional takeaway shown in the story and expandable in replay."""

    caption_label: str | None = None
    """Label for expanding the caption in replay. Defaults to Story note."""

    visual: _ReplayView | Receipt = "account"
    """Show a replay view or compare one expense with its receipt."""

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
        if not isinstance(self.visual, Receipt) and self.visual not in views:
            raise ValueError("Choose a supported chapter view or supply a Receipt.")


@dataclass(frozen=True, kw_only=True)
class Narrative:
    """Read chapters, comparisons and assessments in the supplied order."""

    chapters: tuple[Chapter, ...]
    headline: str | None = None
    """Override the replay title in the chapter reader. If neither is set, use the first story."""

    def __post_init__(self) -> None:
        if not self.chapters:
            raise ValueError("Supply at least one chapter.")
        _optional_text(self.headline, "headline")
