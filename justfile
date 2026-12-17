set windows-shell := ["powershell.exe", "-NoProfile", "-Command"]

mod spec "spec/justfile"

[private]
default:
    @just --list --list-submodules

# Run all Tabacus checks.
check: spec::check
