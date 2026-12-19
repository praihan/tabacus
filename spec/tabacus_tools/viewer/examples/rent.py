"""Build the rent correction walkthrough from three accepted scenarios.

From spec/, run python -m tabacus_tools.viewer.examples.rent OUTPUT.
Choose a new output path. The command refuses to overwrite a file.

Casebook supplies the ledger facts. This example supplies the labels,
notes and comparison links for one review.
"""

import sys
from pathlib import Path

from casebook.execution import run
from scenarios.splits import test_corrections as cases
from tabacus_tools.viewer import Case, render

TITLE = "Correcting rent after payment"
SOURCE = "rent-corrections"


def rent_cases() -> tuple[Case, Case, Case]:
    """Run the three rent scenarios and prepare their linked cases.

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
    return (
        Case(
            settled,
            label="September was settled",
            compare_to=october,
            note=(
                "Jo’s $400 payment still counts. Correcting September’s split raises her share "
                "to $500, leaving $100 to pay."
            ),
        ),
        Case(
            october,
            label="October has its own split",
            compare_to=settled,
            note=(
                "October has its own agreement. Jo owes the same $750 for October "
                "plus $100 more for September."
            ),
        ),
        Case(
            rejected,
            label="Nonmember edit rejected",
            compare_to=settled,
            note=(
                "The proposed split includes someone outside the Circle. "
                "Jo’s $400 payment still covers her full share."
            ),
        ),
    )


def rent_replay() -> str:
    """Build the public walkthrough from the three verified rent cases."""
    return render(*rent_cases(), source=SOURCE, title=TITLE)


if __name__ == "__main__":
    fragment = rent_replay()
    with Path(sys.argv[1]).open("x", encoding="utf-8", newline="\n") as output:
        output.write(fragment)
