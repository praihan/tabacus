"""Connect chapters in reading order to exact locations in replay.

In examples/settlement.py, four chapters visit two executions.

    Chapter       Case          Event    Member
    Two bills     Bo pays $10     2      Ana
    Bo pays       Bo pays $10     3      Ana
    Compare       Bo pays $9      3      Ana
    Assessment    Bo pays $10     3      Ana

The assessment returns to the second chapter's destination. Each page
keeps its own narration and caption.
"""

from dataclasses import dataclass

from ._presentation import Chapter, Narrative
from ._timeline import Destination, Timeline


@dataclass(frozen=True)
class Page:
    """An authored chapter with a validated replay destination."""

    chapter: Chapter
    """Original chapter, including its narration and visual choices."""

    at: Destination
    """Exact execution, Circle, event and member opened by Inspect replay."""

    case_index: int
    """Position in the case menu, independent of the chapter's reading order."""

    @property
    def label(self) -> str:
        """Use the author's label or default to the chapter title, Compare or Assessment."""
        defaults = {
            "chapter": self.chapter.title,
            "comparison": "Compare",
            "assessment": "Assessment",
        }
        return self.chapter.label or defaults[self.chapter.kind]


def pages(narrative: Narrative, selected: dict[int, Timeline]) -> list[Page]:
    """Resolve chapters in order, using the case focus unless the chapter supplies one.

    Raise ValueError if the exact run is missing from the walkthrough
    or the chapter's destination cannot be resolved.
    """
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
