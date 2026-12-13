"""Read-only Casebook evidence for a disposable view. No presentation or review state."""

import json
from pathlib import Path

import click

from casebook.execution import run
from casebook.results import RunResult

from . import candidates, viewer
from .evidence import capture
from .replay import run_cases, stories


def _runs(source: str) -> list[RunResult]:
    """Select a whole numbered item or a single accepted story by exact ID."""
    if source.isdecimal():
        for item in candidates.catalog():
            if item.number == int(source):
                return run_cases(item, set())
        raise click.UsageError(f"Unknown item {source}.")
    directory = candidates.ROOT.parent / "scenarios"
    matches = [
        story
        for path in sorted(directory.rglob("test_*.py"))
        for story in stories(path)
        if story.id == source
    ]
    if len(matches) != 1:
        raise click.UsageError(
            f"Expected one accepted story named {source!r}, found {len(matches)}."
        )
    return [run(matches[0])]


@click.command()
@click.argument("source")
@click.option(
    "--viewer",
    "destination",
    type=click.Path(path_type=Path, dir_okay=False),
    help="Write a new Visualize fragment here instead of printing JSON.",
)
@click.option(
    "--label", "labels", multiple=True, help="Short variation name, once per story in order."
)
def export(source: str, destination: Path | None, labels: tuple[str, ...]) -> None:
    """Replay a numbered item or exact accepted ID. Failed checks still produce evidence."""
    if labels and destination is None:
        raise click.UsageError("Variation labels require --viewer.")
    results = _runs(source)
    stories = [capture(result) for result in results]
    if destination is None:
        click.echo(json.dumps(stories, separators=(",", ":")))
    else:
        try:
            fragment = viewer.render(source, stories, labels=labels)
            with destination.open("x", encoding="utf-8", newline="\n") as output:
                output.write(fragment)
        except (OSError, ValueError) as error:
            raise click.ClickException(str(error)) from error
        for result in results:
            click.echo(f"{'PASS' if result.passed else 'FAIL'}  {result.story_id}")
    if not all(result.passed for result in results):
        raise click.ClickException("Replay stopped at a failed check. See the captured steps.")


if __name__ == "__main__":
    export()
