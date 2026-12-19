"""Resolve chapter destinations, receipt comparisons and the subjects they explain."""

from dataclasses import dataclass
from typing import Literal

from casebook import Member
from casebook.results import RunResult

from ._changes import affected_member
from ._presentation import Chapter, Focus, Narrative, Receipt
from ._timeline import Destination, Stop, Timeline

type Role = Literal["chapter", "comparison", "assessment"]


@dataclass(frozen=True)
class Page:
    """One chapter with its exact inspection point and optional receipt reference."""

    chapter: Chapter
    kind: Role
    label: str
    at: Destination
    reference: Destination | None = None


@dataclass(frozen=True)
class SummarySubject:
    """One explanation shared by the chapters that inspect the same member and event."""

    member: Member | None
    origins: tuple[int, ...] = ()
    focused: bool = False


def summary_subjects(
    stop: Stop, focus: Destination | None, pages: list[Page]
) -> list[SummarySubject]:
    """A review focus wins. Else put the automatic subject first for direct replay.

    Chapter indices refer to the full reader. Only the exact destination can override
    the default, even when different Circles or executions share a local event number.
    """
    if focus is not None and focus.stop is stop:
        return [SummarySubject(focus.member, focused=True)]

    default = affected_member(stop.before, stop.state)
    origins: dict[Member | None, list[int]] = {default: []}
    for index, page in enumerate(pages):
        if page.at.stop is stop:
            origins.setdefault(page.at.member, []).append(index)
    return [SummarySubject(member, tuple(indices)) for member, indices in origins.items()]


def pages(narrative: Narrative, selected: dict[int, Timeline]) -> list[Page]:
    """Resolve every chapter before generating any output. A receipt cannot move Inspect."""

    def resolve(run: RunResult, at: Focus | None) -> Destination:
        timeline = selected.get(id(run))
        if timeline is None:
            raise ValueError("Choose a run in this walkthrough for each chapter or receipt.")
        return timeline.resolve(at)

    def page(chapter: Chapter, kind: Role, default: str) -> Page:
        at = resolve(chapter.run, chapter.at)
        reference = None
        if isinstance(receipt := chapter.visual, Receipt):
            reference = resolve(receipt.reference, receipt.at)
            current, other = at.stop, reference.stop
            if current.group != other.group or current.state.name != other.state.name:
                raise ValueError("Choose a receipt from the same Circle as the chapter.")
            for stop in (current, other):
                if receipt.expense not in stop.state.expenses:
                    raise ValueError(f"Both events must include expense {receipt.expense!r}.")
        return Page(chapter, kind, chapter.label or default, at, reference)

    result = [page(c, "chapter", c.title) for c in narrative.chapters]
    if narrative.comparison:
        result.append(page(narrative.comparison, "comparison", "Compare"))
    if narrative.assessment:
        result.append(page(narrative.assessment, "assessment", "Assessment"))
    return result
