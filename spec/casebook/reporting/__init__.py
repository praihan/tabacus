"""Inspect recorded Casebook results without executing their stories again.

    render_summary()    Verdict, marked focus and final Circle states
    render_trace()      Every attempted action and check in execution order
    render_failure()    Complete trace of a failed run
    failure_details()   Subject, expectation and observation of a failed step

Reports are intended for human inspection. Use the original RunResult for
programmatic analysis, comparisons and visualization.
"""

from .text import Names, failure_details, render_failure, render_summary, render_trace

__all__ = ["Names", "failure_details", "render_failure", "render_summary", "render_trace"]
