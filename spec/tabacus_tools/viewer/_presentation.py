"""Author-facing choices for presenting an execution independently of rendering."""

from dataclasses import KW_ONLY, dataclass
from typing import Literal, get_args

from casebook import Member
from casebook.results import AttemptResult, RunResult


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

    interpretation: Interpretation | None = None
    """Explain the focused moment independently of any comparison."""

    compare_to: RunResult | None = None
    """Link the focus to this exact run in the walkthrough, even when story IDs match."""

    def __post_init__(self) -> None:
        if not self.run.story_id.strip() or not self.run.initial:
            raise ValueError("Each run needs a story ID and a starting Circle.")
        if self.label is not None and not self.label.strip():
            raise ValueError("Supply a nonempty label or omit it to use the story title.")
        if not self.run.passed:
            return
        name = self.run.story_id
        if self.at is not None:
            if self.run.focus is not None:
                raise ValueError(f"{name} already has a Casebook focus.")
            if not any(attempt is self.at.step for attempt in self.run.attempts):
                raise ValueError(f"Choose an attempt from this execution of {name}.")
        elif self.run.focus is None and (
            self.interpretation is not None or self.compare_to is not None
        ):
            raise ValueError(f"{name} needs a focus for an interpretation or comparison.")
        if self.compare_to is self.run:
            raise ValueError(f"{name} cannot link to itself.")


type _ReplayView = Literal["account", "plan", "plan-change", "members", "payments"]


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
    label: str | None = None
    """Navigation label. Defaults to the chapter title, Compare or Assessment by role."""

    caption: str | None = None
    """Optional takeaway or limit on what can be inferred from this event."""

    visual: _ReplayView | Receipt = "account"
    """Show a replay view or compare one expense with its receipt."""

    def __post_init__(self) -> None:
        if not self.title.strip() or not self.narration.strip():
            raise ValueError("Give each chapter a title and narration.")
        if self.label is not None and not self.label.strip():
            raise ValueError("Supply a nonempty chapter label or omit it to use the title.")
        views = get_args(_ReplayView.__value__)
        if not isinstance(self.visual, Receipt) and self.visual not in views:
            raise ValueError("Choose a supported chapter view or supply a Receipt.")


@dataclass(frozen=True, kw_only=True)
class Narrative:
    """Read chapters in order, with an optional contrast and closing assessment."""

    chapters: tuple[Chapter, ...]
    headline: str | None = None
    """Override the replay title in the chapter reader. If neither is set, use the first story."""
    comparison: Chapter | None = None
    assessment: Chapter | None = None

    def __post_init__(self) -> None:
        if not self.chapters:
            raise ValueError("Supply at least one chapter.")
        if self.headline is not None and not self.headline.strip():
            raise ValueError("Supply a nonempty headline or omit it to use the replay title.")
