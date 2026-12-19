"""Resolve chapter destinations and receipt comparisons against the selected runs."""

from dataclasses import dataclass

from casebook.results import RunResult

from ._presentation import Chapter, Focus, Narrative, Receipt
from ._timeline import Destination, Timeline


@dataclass(frozen=True)
class Page:
    """One chapter with its exact inspection point and optional receipt reference."""

    chapter: Chapter
    at: Destination
    reference: Destination | None = None

    @property
    def label(self) -> str:
        """Use the author's label or the default for this kind of chapter."""
        defaults = {
            "chapter": self.chapter.title,
            "comparison": "Compare",
            "assessment": "Assessment",
        }
        return self.chapter.label or defaults[self.chapter.kind]


def pages(narrative: Narrative, selected: dict[int, Timeline]) -> list[Page]:
    """Resolve every chapter before generating any output. A receipt cannot move Inspect."""

    def resolve(run: RunResult, at: Focus | None) -> Destination:
        timeline = selected.get(id(run))
        if timeline is None:
            raise ValueError("Choose a run in this walkthrough for each chapter or receipt.")
        return timeline.resolve(at)

    result = []
    for chapter in narrative.chapters:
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
        result.append(Page(chapter, at, reference))
    return result
