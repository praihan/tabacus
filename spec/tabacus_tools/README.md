# Tabacus research tools

`tabacus_tools` helps us investigate what the Tabacus rules mean for members
and explain what we discover. For the Codex skills, see
[Exploration and review](../exploration/README.md).

## How the pieces fit together

[Casebook](../casebook/README.md) runs stories against the
[reference model](../tabacus_rules/__init__.py). Each execution produces a
**recorded run** containing the actions, balances, observations and checks
along the way.

```mermaid
flowchart LR
    accTitle: How Tabacus research tools use recorded evidence
    accDescr: Accepted scenarios and research stories produce recorded runs. Research compares runs to verify findings. The viewer presents runs directly or through a verified finding.

    accepted[Accepted scenarios] --> runs[Recorded runs]
    stories[Research stories] --> runs
    runs -->|Compare| verification[Verification]
    runs -->|Replay| viewer[Walkthrough]
    verification -->|Select for review| viewer
```

| Component | Responsibility |
| --- | --- |
| [`replay.py`](replay.py) | Run Casebook stories and locate the first difference between executions. |
| [`research.py`](research.py) | Manage findings, verify their evidence and select stories for review. |
| [`viewer/`](viewer/) | Turn recorded runs into interactive walkthroughs and narrated stories. |

We can investigate behavior without building a visualization, or visualize
an accepted scenario without creating a finding. The reference model owns
the financial calculations. The viewer presents the same recorded facts
we inspected in Python.

## What makes a finding trustworthy?

A **finding** is a self-contained observation about the rules. Its folder
contains a written explanation and the executable stories that demonstrate it.
Verification runs those stories twice, compares the results and keeps the
first execution alongside any issues it discovers.

| Outcome | What goes to review |
| --- | --- |
| All checks pass | The example and an optional comparison story. |
| A check fails consistently | Only the stories that reproduce the failure. |
| The stories are invalid or inconsistent across runs | Review is blocked until the problem is resolved. |

A reproducible failure can be valuable evidence. In review, we decide
whether the observed behavior is desirable.

## An example

Suppose Jo has paid her $400 share of September’s rent. Both members are
settled. Maya then corrects their agreement from a 60/40 split to equal
shares. What happens to Jo’s balance?

An [accepted Casebook scenario](../scenarios/splits/test_corrections.py)
demonstrates this behavior.

```python
from tabacus_tools import replay, viewer

# Run the accepted scenario.
(run,) = replay.run_scenarios("splits.correct_settled_rent")

# Locate the correction marked by the scenario author.
correction = run.focus
assert correction and correction.focus_member

# Inspect Jo's balance before and after the correction.
jo = correction.focus_member
print(correction.before.balances[jo].cents)  # 0
print(correction.after.balances[jo].cents)  # -10000

# Build an interactive walkthrough from the same recorded run.
html = viewer.render(run)
```

Jo’s original payment still counts. Her corrected share is $500, leaving
her owing $100. The walkthrough opens at the correction from Jo’s perspective.

## Starting and completing a finding

`research.start(name)` creates or resumes a `WIP-` folder. Work in progress
stays out of the review list. `research.complete(folder)` verifies the
finding and removes the prefix when it is ready for review.
`research.reopen(name)` returns it to work in progress with the same name.

## Further reading

- [Writing a finding](../exploration/writing-findings.md)
- [Inspecting a recorded moment](../casebook/README.md#inspecting-a-recorded-moment)
- [Building a walkthrough](../../.agents/skills/tabacus-visualize/references/viewer.md)
- [Development checks](../README.md#run-from-this-directory)
