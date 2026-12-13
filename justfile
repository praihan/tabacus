set windows-shell := ["powershell.exe", "-NoProfile", "-Command"]
set working-directory := "spec"

venv := if os() == "windows" { ".venv/Scripts/python.exe" } else { ".venv/bin/python" }
python := if path_exists(justfile_directory() / "spec" / venv) == "true" { venv } else { "uv run --locked python" }
cli := python + " -B -m exploration"

# Show open findings and the count of routine coverage candidates.
default: inbox

# See what's waiting, without running any candidate code.
inbox:
    @{{cli}} inbox

# Discuss the inbox or a specific finding with Codex.
[arg("number", pattern="[0-9]*")]
review number="":
    @{{cli}} review {{number}}

# Trace one item, or check all open candidates.
[arg("number", pattern="[0-9]*")]
replay number="":
    @{{cli}} replay {{number}}

# List product decisions and which ones have been folded into the spec.
decisions:
    @{{cli}} decisions

# Check research records and product decision references.
validate:
    @{{cli}} validate

# Start one supervised exploration in an interactive Codex session.
explore:
    @codex -C exploration --sandbox workspace-write "Follow EXPLORER.md for one supervised Tabacus investigation. Choose a question from research.md or explain a better one. For a promising story, ask one fresh subagent with no inherited history for the independent member prediction if available. Update research.md, present the result and stop."
