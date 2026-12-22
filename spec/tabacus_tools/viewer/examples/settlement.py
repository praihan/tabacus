"""A narrated comparison of two recorded lunch payments from the authoring guide.

From spec/, run python -m tabacus_tools.viewer.examples.settlement OUTPUT
to save a new, offline copy of the guided walkthrough.
"""

import sys
from pathlib import Path

from casebook import expense, payment
from casebook.execution import run
from scenarios.settlement.test_plans import (
    ana,
    case_below_half_keeps_recipients,
    case_half_payment_changes_both_recipients,
)
from tabacus_tools import viewer

TITLE = "Who gets Ana's $10?"


def settlement_story() -> tuple[tuple[viewer.Case, viewer.Case], viewer.Narrative]:
    """Use the same original attempts for the chapter destinations and the case links."""
    half = run(case_half_payment_changes_both_recipients)
    part = run(case_below_half_keeps_recipients)
    for result in (half, part):
        if not result.passed:
            raise ValueError(f"{result.story_id} failed at {result.steps[-1].location}.")

    half_payment = half.recorded_step(payment("half"))
    part_payment = part.recorded_step(payment("part"))
    cases = (
        viewer.Case(
            half,
            label="Bo pays $10",
            at=viewer.Focus(half_payment, member=ana),
            compare_to=part,
        ),
        viewer.Case(
            part,
            label="Bo pays $9",
            at=viewer.Focus(part_payment, member=ana),
            compare_to=half,
        ),
    )

    lunch = half.recorded_step(expense("lunch"))

    story = viewer.Narrative(
        chapters=(
            viewer.Chapter(
                half,
                at=viewer.Focus(lunch, member=ana),
                label="Two bills",
                title="Ana owes $10 for coffee",
                narration="Dev paid for Ana's coffee. Cy covered Bo's $20 lunch.",
                caption="Tabacus suggests Ana pay Dev and Bo pay Cy.",
                caption_label="Takeaway",
                visual="plan",
            ),
            viewer.Chapter(
                half,
                label="Bo pays",
                title="Ana’s suggested recipient changes",
                narration=(
                    "Bo pays Cy half his lunch bill. Ana still owes $10, but Tabacus now "
                    "suggests she pay Cy instead of Dev."
                ),
                caption=(
                    "Both pairings take two payments. Ana comes first by sender ID, "
                    "and Cy has the lower recipient ID."
                ),
                caption_label="Why Cy?",
                visual="plan-change",
            ),
            viewer.Chapter(
                part,
                kind="comparison",
                title="What if Bo pays Cy $9 instead?",
                narration=(
                    "Bo still owes $11. Ana still owes $10, and Tabacus keeps her paired with Dev."
                ),
                caption=(
                    "Only the original pairing settles everyone in two payments. "
                    "Dev can collect exactly $10 and Cy can collect $11."
                ),
                caption_label="Why Dev?",
                visual="plan",
            ),
            viewer.Chapter(
                half,
                kind="assessment",
                title="Ana's balance alone hides the change",
                narration=(
                    "Ana would need to check the recipient again to follow the new suggestion."
                ),
                caption=(
                    "The story does not establish whether Ana saw or acted on either suggestion."
                ),
                visual="plan-change",
            ),
        ),
    )
    return cases, story


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m tabacus_tools.viewer.examples.settlement OUTPUT")
    cases, story = settlement_story()
    fragment = viewer.render(*cases, title=TITLE, narrative=story)
    with Path(sys.argv[1]).open("x", encoding="utf-8", newline="\n") as output:
        output.write(fragment)
