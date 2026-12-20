# Tabacus research tools

`tabacus_tools` helps us investigate what the Tabacus rules mean for members
and explain what we discover.

For the Codex workflows, see [Exploration and review](../exploration/README.md).

## How the pieces fit together

[Casebook](../casebook/README.md) executes stories against the reference
model. Each execution produces a **recorded run** containing the actions,
observations, balances and checks along the way.

```mermaid
flowchart LR
    accTitle: How the research tools use recorded evidence
    accDescr: Accepted scenarios and research examples produce recorded runs. Verification compares repeated executions. The viewer presents recorded evidence directly or through a verified finding.

    accepted[Accepted scenarios] --> runs[Recorded runs]
    examples[Research examples] --> runs
    runs -->|Compare| verification[Verification]
    runs -->|Replay| viewer[Walkthrough]
    verification -->|Select for review| viewer
```

| Component | Responsibility |
| --- | --- |
| [`replay.py`](replay.py) | Run stories and [compare recorded runs](_comparison.py) |
| [`research.py`](research.py) | Verify evidence, select stories for review and manage [finding folders](_storage.py) |
| [`viewer/`](viewer/README.md) | Present recorded runs as interactive replays and narrated stories |

Research works independently of visualization. The viewer presents the
same recorded facts we inspect in Python, without rerunning stories or
recalculating balances.

## What makes a finding trustworthy?

A **finding** is a self-contained observation supported by executable stories.

Verification runs those stories twice and compares the results. It preserves
the first execution alongside any issues.

- Passing stories establish reproducible observations.
- Consistently failed expectations provide evidence for review.
- Invalid stories or inconsistent executions block review.

Whether the observed behavior is desirable remains a product decision.

## Inspecting a correction

Suppose Jo has paid her $400 share of September's rent. Both members are
settled. Maya then corrects their agreement from a 60/40 split to equal shares.

What happens to Jo's balance?

```python
from tabacus_tools import replay, viewer

# Run the accepted scenario.
(result,) = replay.run_scenarios("splits.correct_settled_rent")
assert result.passed

# Find the correction marked by the author.
correction = result.focus
assert correction and correction.focus_member

# Read Jo's balance on either side of the correction.
jo = correction.focus_member
print(correction.before.balances[jo].cents)  # 0
print(correction.after.balances[jo].cents)  # -10000

# Build a walkthrough from the same run.
html = viewer.render(result)
```

Jo's original payment still counts. Her corrected share is $500, leaving
her owing $100.

The walkthrough opens at the correction from Jo's perspective. See the
[accepted scenario](../scenarios/splits/test_corrections.py).

## Working with findings

Keep each finding independently removable. Other findings must remain
verifiable when its folder is removed.

A `WIP-` folder identifies unfinished research. Completing a finding verifies
its evidence and makes it available for review. Reopening it preserves its
name and temporarily removes it from review.

See the [finding lifecycle functions](research.py) for the Python API.

## Further reading

- [Writing a finding](../exploration/writing-findings.md)
- [Inspecting a recorded moment](../casebook/README.md#inspecting-a-recorded-moment)
- [Building a walkthrough](../../.agents/skills/tabacus-explain/references/viewer.md)
- [Development checks](../README.md#development)
