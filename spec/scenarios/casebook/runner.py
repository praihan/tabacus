"""Run a Casebook declaration against the public Tabacus model."""

from tabacus import Circle, Edit, RuleViolation

from .declarations import Fixture, Scenario


def run(story: Fixture | Scenario) -> Circle:
    """Build the starting snapshot, run each step in order, and return the final Circle."""
    circle = run(story.start) if isinstance(story.start, Fixture) else story.start
    for number, step in enumerate(story.steps, start=1):
        try:
            if isinstance(step, Edit):
                circle = circle.with_change(step.change, by=step.by, recorded_at=step.recorded_at)
            else:
                step.check(circle)
        except (AssertionError, RuleViolation) as error:
            error.add_note(f"Casebook {story.id}, step {number}: {story.title}")
            raise
    return circle
