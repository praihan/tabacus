"""Present Casebook results as read-only, interactive walkthroughs.

Use render_finding for a verification. For a custom walkthrough, pass
recorded runs to render and wrap any that need guidance in Case.
Interpretations belong to the walkthrough. The original Casebook
commentary and recorded results remain intact.
"""

from ._render import Case, Focus, Interpretation, render, render_finding

__all__ = ["Case", "Focus", "Interpretation", "render", "render_finding"]
