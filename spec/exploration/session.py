"""Launch a supervised assignment from the part of the spec it may edit."""

import subprocess
import sys
from pathlib import Path

import click


def launch(directory: Path, prompt: str) -> None:
    """Start interactive Codex, or hand the task to the calling agent without a terminal."""
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        click.echo("No interactive terminal. Continue in the current Codex session with this task:")
        click.echo(prompt)
        return
    result = subprocess.run(
        ["codex", "--sandbox", "workspace-write", prompt], cwd=directory, check=False
    )
    if result.returncode:
        raise click.ClickException(
            f"Codex exited with status {result.returncode}. Check just inbox."
        )
