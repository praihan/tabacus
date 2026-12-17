"""Build the rent correction walkthrough from three accepted scenarios.

From spec/, run python -m tabacus_tools.viewer.examples.rent OUTPUT.
Choose a new output path. The command refuses to overwrite a file.

Casebook supplies the ledger facts. This example supplies the labels,
interpretations and comparison links for one review.
"""

import sys
from pathlib import Path

from casebook.execution import run
from scenarios.splits import test_corrections as cases
from tabacus_tools.viewer import Case, Guide, Interpretation, render


def rent_replay() -> str:
    """Run the three rent scenarios and return their walkthrough as HTML.

    Each story opens at its own marked correction, so the reader can
    compare the same decision even when October adds two earlier events.
    A failed scenario raises ValueError before the walkthrough is built.
    """
    runs = (
        run(cases.case_correct_settled_rent),
        run(cases.case_correction_stops_at_next_definition),
        run(cases.case_rejected_edit_preserves_settlement),
    )
    for result in runs:
        if not result.passed:
            raise ValueError(f"{result.story_id} failed at {result.steps[-1].location}.")

    settled, october, rejected = runs
    return render(
        Case(
            settled,
            label="September was settled",
            guide=Guide(
                compare_to=october,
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
                ),
            ),
        ),
        Case(
            october,
            label="October has its own split",
            guide=Guide(
                compare_to=settled,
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
                ),
            ),
        ),
        Case(
            rejected,
            label="Nonmember edit rejected",
            guide=Guide(
                compare_to=settled,
                interpretation=Interpretation(
                    question="Why is Jo still settled?",
                    explanation="The proposed split includes someone outside the Circle.",
                    takeaway="The rejection leaves Jo's $400 share and payment intact.",
                ),
            ),
        ),
        source="rent-corrections",
        title="Correcting rent after payment",
    )


if __name__ == "__main__":
    fragment = rent_replay()
    with Path(sys.argv[1]).open("x", encoding="utf-8", newline="\n") as output:
        output.write(fragment)
