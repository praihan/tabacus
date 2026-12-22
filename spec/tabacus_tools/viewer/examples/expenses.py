"""A single correction changes two utility bills after Jo has paid her original share.

Run python -m tabacus_tools.viewer.examples.expenses OUTPUT from spec/ to
save an offline walkthrough without overwriting an existing file.
"""

import sys
from pathlib import Path

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from casebook.execution import run
from casebook.results import RunResult
from scenarios.fixtures.maya_and_jo import jo, maya
from tabacus_tools import viewer

TITLE = "Why does Jo owe another $25?"


@scenario(id="viewer.utilities", start=circle("Home", members=(maya, jo)))
def _utilities() -> Steps:
    """Two utility bills share an agreement. Groceries have a separate split."""
    utilities = named_split("utilities")
    january = utilities.definition("january")
    electricity, internet, groceries = (
        expense("electricity"),
        expense("internet"),
        expense("groceries"),
    )
    first, fifth = day("2026-01-01"), day("2026-01-05")
    halves = equal_weights(maya, jo)

    yield january.starts_on(first, weights={maya: 2, jo: 1}).recorded_by(
        maya, at=instant("2026-01-01 09:00Z")
    )
    yield maya.pays_for(electricity.id, dollars(90), on=first, split=utilities).recorded_by(
        maya, at=instant("2026-01-01 10:00Z")
    )
    yield maya.pays_for(internet.id, dollars(60), on=first, split=utilities).recorded_by(
        maya, at=instant("2026-01-01 10:05Z")
    )
    yield maya.pays_for(groceries.id, dollars(30), on=fifth, split=halves).recorded_by(
        maya, at=instant("2026-01-05 18:00Z")
    )
    yield jo.pays(maya, dollars(65), on=fifth, id="january").recorded_by(
        jo, at=instant("2026-01-05 19:00Z")
    )
    yield expect(
        group.everyone_is_settled(),
        electricity.has_shares({maya: dollars(60), jo: dollars(30)}),
        internet.has_shares({maya: dollars(40), jo: dollars(20)}),
        groceries.has_shares({maya: dollars(15), jo: dollars(15)}),
    )
    correction = january.correct(weights=halves).recorded_by(maya, at=instant("2026-01-06 09:00Z"))
    yield correction.focus_on(
        jo, note="Jo’s $65 payment still counts. Groceries used their own split."
    )
    yield expect(
        electricity.has_shares({maya: dollars(45), jo: dollars(45)}),
        internet.has_shares({maya: dollars(30), jo: dollars(30)}),
        groceries.has_shares({maya: dollars(15), jo: dollars(15)}),
        payment("january").has_applied_amount(dollars(65)),
        jo.owes(dollars(25)),
        group.suggests(suggested_payment(jo, maya, dollars(25))),
    )


def expense_story() -> RunResult:
    """Run this illustrative story and verify both sides of the correction."""
    result = run(_utilities)
    if not result.passed:
        raise ValueError(f"{result.story_id} failed at {result.steps[-1].location}.")
    return result


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m tabacus_tools.viewer.examples.expenses OUTPUT")
    fragment = viewer.render(expense_story(), title=TITLE)
    with Path(sys.argv[1]).open("x", encoding="utf-8", newline="\n") as output:
        output.write(fragment)
