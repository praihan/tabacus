"""Inspect recorded Casebook runs without executing their stories again.

Use render_summary() to compare outcomes across runs and render_trace()
to examine individual actions and checks.

Both produce text for inspection. Use the original RunResult for
programmatic analysis, comparisons and visualization.
"""

from .text import Names, failure_details, render_failure, render_summary, render_trace

__all__ = ["Names", "failure_details", "render_failure", "render_summary", "render_trace"]
