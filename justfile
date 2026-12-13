set windows-shell := ["powershell.exe", "-NoProfile", "-Command"]
set working-directory := "spec"

# A bare invocation should never start an investigation.
[private]
default:
    @just --list

# Start one supervised exploration in an interactive Codex session.
explore:
    @codex -C exploration --sandbox workspace-write "Follow EXPLORER.md for one supervised Tabacus investigation. Choose a question from research.md or explain a better one. For a promising story, ask one fresh subagent with no inherited history for the independent member prediction if available. Update research.md, present the result and stop."
