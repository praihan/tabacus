# Tabacus research tools

`tabacus_tools` helps us investigate what the Tabacus rules mean for members.

A **finding** is a self-contained piece of research. Its folder holds a
written observation and the Casebook stories that demonstrate it. You can
replay and verify that finding independently of the rest of the collection.

## How the pieces fit together

[Casebook](../casebook/README.md) runs each story against the reference
model and records what happened in a `RunResult`.

```mermaid
flowchart TD
    accTitle: How Tabacus uses a recorded story
    accDescr: Casebook runs stories from findings or accepted scenarios. Inspection, verification and visualization all use the recorded results.

    finding[Finding] --> replay[Replay]
    scenarios[Accepted scenarios] --> replay
    replay --> book[Casebook]
    book --> result[RunResult]
    result --> inspect[Inspect a moment]
    result --> verify[Compare two runs]
    result --> viewer[Show a walkthrough]
```

| Where to look | Responsibility |
| --- | --- |
| [`research.py`](research.py) | Manage findings and select stories for review |
| [`replay.py`](replay.py) | Run stories through Casebook and identify the first difference between runs |
| [`viewer/`](viewer/) | Turn recorded results into interactive walkthroughs |

Verification works without the viewer. The viewer can present the same
results again without rerunning the story or recalculating balances.

## Comparing two payments

Suppose Jo owes Maya $20 for groceries. In one story Jo pays $15 today
and $5 tomorrow. In the other she pays all $20 today. Both stories end
with Jo settled. To see the difference, the author marks today's payment
as the **focus** in each story.

```python
from pathlib import Path

from tabacus_tools import research


def compare_payments(folder: Path) -> None:
    finding = research.read_finding(folder)  # Read one finding from disk.
    checked = finding.verify()               # Run its stories twice and compare.
    if checked.issues:                       # Report any problems first.
        raise ValueError(checked.issues)

    for run in finding.for_review(checked.runs):  # Select the example and control.
        payment = run.focus                       # Find today's marked payment.
        if payment and payment.focus_member:      # Skip unmarked stories.
            jo = payment.focus_member             # Identify the marked member.
            balance = payment.after.balances[jo]  # Read her balance after paying.
            print(run.story_id, balance.cents)    # Show the signed amount in cents.
```

The first balance is `-500` cents because Jo still owes $5. The second is `0`.
Looking only at the final balances would hide that difference.

## Starting and completing a finding

`research.start` opens a new or existing finding for editing in a `WIP-`
folder. `research.complete` verifies its stories before it enters review.
A reproducible failed expectation is useful evidence. Inconsistent results
keep the finding in progress. See the [finding guide](../exploration/records.md).

## Further reading

- [Exploration and review](../exploration/README.md)
- [Inspecting a recorded moment](../casebook/README.md#inspecting-a-recorded-moment)
- [Building a walkthrough](../../.agents/skills/tabacus-visualize/references/viewer.md)
- [Development checks](../README.md#run-from-this-directory) and [viewer tests](viewer/tests/viewer.test.cjs)
  (`node --test tabacus_tools/viewer/tests/viewer.test.cjs` from `spec/` with Node 20+)
