"""Present Casebook results as read-only, interactive walkthroughs.

Use render_finding for a verification. Pass recorded runs directly to
render or use Case to customize a walkthrough. Notes and chapters
leave the original Casebook commentary and recorded results intact.
"""

from ._presentation import Case, Chapter, Focus, Narrative, Receipt
from ._render import render, render_finding

__all__ = [
    "Case",
    "Chapter",
    "Focus",
    "Narrative",
    "Receipt",
    "render",
    "render_finding",
]
