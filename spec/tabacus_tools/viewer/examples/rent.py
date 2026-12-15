"""Recreate the three-case rent walkthrough from live Casebook declarations.

Run from spec/ with python -m tabacus_tools.viewer.examples.rent OUTPUT.
Only the presentation choices live here. All ledger rows come from Casebook.
"""

import sys
from pathlib import Path

from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo
from scenarios.splits import test_corrections as cases
from tabacus_tools.viewer import Focus, Interpretation, render


def rent_replay() -> str:
    """Open each case on its correction, even where October adds two earlier events."""
    settled = cases.case_correct_settled_rent
    october = cases.case_correction_stops_at_next_definition
    rejected = cases.case_rejected_edit_preserves_settlement
    runs = [run(case) for case in (settled, october, rejected)]
    for result in runs:
        if not result.passed:
            raise ValueError(f"{result.story_id} failed at {result.steps[-1].location}.")

    return render(
        runs,
        source="rent-corrections",
        title="Correcting rent after payment",
        labels=("September was settled", "October has its own split", "Nonmember edit rejected"),
        focus={
            settled.id: Focus(
                member_id=jo.id,
                event=4,
                interpretation=Interpretation(
                    question="Why is rent due again?",
                    explanation=(
                        "Jo paid the full amount the two of them agreed on at the time. "
                        "Maya then changed the agreement that covered September. The payment "
                        "still counts, but it no longer covers Jo’s whole share."
                    ),
                    takeaway=(
                        "It would be easy to expect a new split to apply only to future bills. "
                        "Here Maya edited an existing agreement. Starting a new agreement "
                        "in October would leave September alone."
                    ),
                    compare_to=october.id,
                ),
            ),
            october.id: Focus(
                member_id=jo.id,
                event=6,
                interpretation=Interpretation(
                    question="Why only September?",
                    explanation=(
                        "Both expenses use the rent split. Jo entered a new agreement starting "
                        "October 1, the very day of the October bill. That bill keeps its own "
                        "split even after Maya corrects September."
                    ),
                    takeaway=(
                        "The suggestion combines what was already due for October with the "
                        "difference from September. Only the September row changed."
                    ),
                    compare_to=settled.id,
                ),
            ),
            rejected.id: Focus(
                member_id=jo.id,
                event=4,
                interpretation=Interpretation(
                    question="Why is Jo still settled?",
                    explanation="The proposed split includes someone outside the Circle.",
                    takeaway="The rejection leaves Jo's $400 share and payment intact.",
                    compare_to=settled.id,
                ),
            ),
        },
    )


if __name__ == "__main__":
    fragment = rent_replay()
    with Path(sys.argv[1]).open("x", encoding="utf-8", newline="\n") as output:
        output.write(fragment)
