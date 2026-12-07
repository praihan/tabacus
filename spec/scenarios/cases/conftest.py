"""Collect each case_* declaration as one independently selectable pytest item."""

import pytest

from scenarios.casebook import Scenario
from scenarios.casebook.execution import run
from scenarios.casebook.reporting import render_failure

_case_locations = pytest.StashKey[dict[str, str]]()


def pytest_pycollect_makeitem(
    collector: pytest.Collector, name: str, obj: object
) -> pytest.Function | None:
    if not isinstance(collector, pytest.Module) or not name.startswith("case_"):
        return None
    if not isinstance(obj, Scenario):
        return None

    locations = collector.session.stash.setdefault(_case_locations, {})
    location = f"{collector.nodeid}::{name}"
    if obj.id in locations:
        raise collector.CollectError(
            f"Duplicate Casebook ID {obj.id!r} in {locations[obj.id]} and {location}."
        )
    locations[obj.id] = location

    def execute() -> None:
        result = run(obj)
        if not result.passed:
            pytest.fail(render_failure(result), pytrace=False)

    execute.__doc__ = obj.title
    return pytest.Function.from_parent(collector, name=obj.id, callobj=execute)
