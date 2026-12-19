"""A narrated comparison of two recorded lunch payments from the authoring guide.

From spec/, run python -m tabacus_tools.viewer.examples.settlement OUTPUT
to save a new, offline copy of the guided walkthrough.
"""

import sys
from pathlib import Path

from casebook import expense, payment
from scenarios.settlement.test_plans import ana
from tabacus_tools import replay, viewer

TITLE = "Who gets Ana's $10?"


def settlement_story() -> tuple[tuple[viewer.Case, viewer.Case], viewer.Narrative]:
    """Use the same original attempts for the chapter destinations and the case links."""
    half, part = replay.run_scenarios(
        "settlement.half_payment_changes_both_recipients",
        "settlement.below_half_keeps_recipients",
    )
    for result in (half, part):
        if not result.passed:
            raise ValueError(f"{result.story_id} failed at {result.steps[-1].location}.")

    half_payment = half.recorded_step(payment("half"))
    part_payment = part.recorded_step(payment("part"))
    switch = viewer.Interpretation(
        question="Why is Ana now asked to pay Cy?",
        explanation="Two plans tie. Ana comes first by member ID and Cy has the lower recipient ID.",
        takeaway="Ana still owes $10. Only her suggested recipient changed.",
    )

    same = viewer.Interpretation(
        question="Why is Ana still asked to pay Dev?",
        explanation="Bo owes $11. Only the original pairing settles everyone in two transfers.",
        takeaway="Ana can follow the original suggestion.",
    )

    cases = (
        viewer.Case(
            half,
            label="Bo pays $10",
            at=viewer.Focus(half_payment, member=ana),
            interpretation=switch,
            compare_to=part,
        ),
        viewer.Case(
            part,
            label="Bo pays $9",
            at=viewer.Focus(part_payment, member=ana),
            interpretation=same,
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
                visual="plan",
            ),
            viewer.Chapter(
                half,
                label="Bo pays",
                title="Ana's suggestion switches to Cy",
                narration=(
                    "Bo sends Cy $10. Now both debtors owe $10 and both creditors can collect $10."
                ),
                caption="Either pairing takes two transfers. Member IDs break the tie.",
                visual="plan-change",
            ),
        ),
        comparison=viewer.Chapter(
            part,
            title="What if Bo sends $9?",
            narration="Bo still owes $11. Ana's suggested recipient stays Dev.",
            visual="plan",
        ),
        assessment=viewer.Chapter(
            half,
            title="Ana's balance alone hides the change",
            narration="Ana would need to check the recipient again to follow the new suggestion.",
            caption="The story does not establish whether Ana saw or acted on either suggestion.",
            visual="plan-change",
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
