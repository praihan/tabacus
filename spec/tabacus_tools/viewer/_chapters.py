"""Resolve chapter destinations against the selected runs."""

from dataclasses import dataclass

from ._presentation import Chapter, Narrative
from ._timeline import Destination, Timeline


@dataclass(frozen=True)
class Page:
    """One chapter with its exact inspection point."""

    chapter: Chapter
    at: Destination
    case_index: int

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
    """Verify the exact execution and attempt before producing any output."""
    result = []
    for chapter in narrative.chapters:
        timeline = selected.get(id(chapter.run))
        if timeline is None:
            raise ValueError("Choose a run in this walkthrough for each chapter.")
        at = timeline.focus
        if chapter.at is not None or at is None:
            at = timeline.resolve(chapter.at)
        result.append(Page(chapter, at, timeline.index))
    return result
