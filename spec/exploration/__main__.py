"""Launch supervised sessions and inspect the files they maintain."""

import click

from . import candidates
from .candidates import Candidate, catalog
from .replay import render, run_cases
from .session import launch


@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx: click.Context) -> None:
    """Discuss Tabacus findings, inspect evidence and check decision records."""
    if ctx.invoked_subcommand is None:
        ctx.invoke(inbox)


@cli.command()
def inbox() -> None:
    """Show open questions and routine coverage without running cases."""
    items = catalog()
    questions = [item for item in items if item.status == "open"]
    findings = [item for item in questions if item.queue == "findings"]
    click.echo(f"Open findings ({len(findings)})    just review")
    for item in findings:
        click.echo(f"  {item.title}")
    coverage = [str(item.number) for item in questions if item.queue == "coverage"]
    click.echo(
        f"Routine coverage ({len(coverage)})"
        + (f"    items {', '.join(coverage)}" if coverage else "")
    )


@cli.command()
def decisions() -> None:
    """List product decisions and their destinations in the spec."""
    records = candidates.decisions(catalog())
    if not records:
        click.echo("No product decisions recorded yet.")
    for record in records:
        state = (
            "superseded"
            if record.status == "superseded"
            else (", ".join(record.folded_into) or "awaiting spec update")
        )
        related = ", ".join(f"{n:03}" for n in record.findings)
        click.echo(
            f"{record.id}  {record.title}  [{state}]" + (f"  ({related})" if related else "")
        )


@cli.command()
def validate() -> None:
    """Check metadata and references without executing candidate stories."""
    items = catalog()
    records = candidates.decisions(items)
    click.echo(f"Valid records for {len(items)} inbox items and {len(records)} product decisions.")


def _select(number: int | None) -> list[Candidate]:
    """An explicit number addresses an item in either queue, including archived evidence."""
    items = catalog()
    if number is None:
        return items
    for item in items:
        if item.number == number:
            return [item]
    raise click.UsageError(f"Unknown item {number}. Run just inbox.")


@cli.command()
@click.argument("number", type=int, required=False)
def review(number: int | None) -> None:
    """Start a conversation about the whole inbox or one NUMBER."""
    focus = "Show the open inbox or resume the unfinished discussion."
    if number is not None:
        item = _select(number)[0]
        click.echo(item.title)
        focus = (
            f"Start with item {item.number:03} and its saved notes, including any open question."
        )
    launch(
        candidates.ROOT,
        "Use $tabacus-review (../../.agents/skills/tabacus-review/SKILL.md) "
        f"and follow REVIEWER.md here in spec/exploration/. {focus}",
    )


@cli.command()
@click.argument("number", type=int, required=False)
def replay(number: int | None) -> None:
    """Show one timeline by NUMBER, or check every open story."""
    seen: set[str] = set()
    failed = False
    for item in _select(number):
        if number is None and item.status != "open":
            continue
        click.echo(item.title)
        for result in run_cases(item, seen):
            click.echo(render(result, detail=number is not None))
            failed |= not result.passed
    if failed:
        raise click.ClickException("One or more cases failed.")


if __name__ == "__main__":
    try:
        cli()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from None
