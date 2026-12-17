"""Link a temporary reading order to the same recorded runs as the detailed replay."""

from dataclasses import KW_ONLY, dataclass
from typing import Literal, assert_never, get_args

lazy from casebook.results import AttemptResult, RunResult

lazy from ._render import Case, Focus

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

    def _prepare(self, cases: tuple[Case, ...], keys: dict[int, str]) -> dict[str, object]:
        """Resolve each link before capture. Never serialize the run or step a second time."""
        selected = {id(case.run): case for case in cases}

        def resolve(run: RunResult, at: Focus | None) -> tuple[AttemptResult, dict[str, object]]:
            case = selected.get(id(run))
            if case is None:
                raise ValueError("Choose a run in this walkthrough for each chapter or receipt.")
            step, event, member = case._position(at)
            group = step.location.group_key
            return step, {
                "story": keys[id(run)],
                "group": group,
                "circle": run.initial[group].name,
                "position": event,
                "member": {"id": str(member.id), "name": member.name},
            }

        default_labels = {"comparison": "Compare", "assessment": "Assessment"}

        def page(chapter: Chapter, kind: str) -> dict[str, object]:
            step, at = resolve(chapter.run, chapter.at)
            result: dict[str, object] = {
                "kind": kind,
                "label": chapter.label or default_labels.get(kind, chapter.title),
                "title": chapter.title,
                "narration": chapter.narration,
                "caption": chapter.caption,
                "at": at,
            }
            match chapter.visual:
                case str() as view:
                    result["visual"] = view
                case Receipt(run, expense=expense, at=focus):
                    reference_step, reference = resolve(run, focus)
                    if at["group"] != reference["group"] or at["circle"] != reference["circle"]:
                        raise ValueError("Choose a receipt from the same Circle as the chapter.")
                    for snapshot in (step.after, reference_step.after):
                        if expense not in snapshot.expenses:
                            raise ValueError(f"Both events must include expense {expense!r}.")
                    result.update(visual="receipt", expense=expense, reference=reference)
                case _:
                    assert_never(chapter.visual)
            return result

        pages = [page(chapter, "chapter") for chapter in self.chapters]
        if self.comparison is not None:
            pages.append(page(self.comparison, "comparison"))
        if self.assessment is not None:
            pages.append(page(self.assessment, "assessment"))
        return {"headline": self.headline, "pages": pages}
