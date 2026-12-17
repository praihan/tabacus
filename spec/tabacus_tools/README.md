# Tabacus research tools

`tabacus_tools` helps us investigate what the Tabacus rules mean for members.

A **finding** is a self-contained piece of research. Its folder holds a
written observation and the Casebook stories that demonstrate it.

## How the pieces fit together

Reading a finding loads its written record. Calling `finding.verify()`
runs its stories twice through [Casebook](../casebook/README.md) and
compares the results. The returned `Verification` keeps the finding,
the first set of results and any issues together.

```mermaid
flowchart TD
    accTitle: From a finding to a walkthrough
    accDescr: Verification keeps the finding and its recorded results together. You can inspect all runs. Blockers prevent review. Otherwise review shows failures or the example and optional control.

    finding[Finding] -->|Run twice and compare| checked[Verification]
    checked --> inspect[Inspect all runs and issues]
    checked -->|No blockers| review[Select stories for review]
    review -->|Any failures| failed[Failed stories only]
    review -->|All pass| examples[Example and optional control]
    failed --> viewer[Walkthrough]
    examples --> viewer
```

| Where to look | Responsibility |
| --- | --- |
| [`research.py`](research.py) | Manage findings, verify evidence and select stories for review |
| [`replay.py`](replay.py) | Run stories through Casebook and identify the first difference between runs |
| [`viewer/`](viewer/) | Turn recorded results into interactive walkthroughs |

The viewer uses the evidence you inspected, even if the files have since
changed. To pick up edits, read the finding again and verify it.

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
    checked = finding.verify()  # Run its stories twice and compare.
    selection = checked.for_review()  # Raise ValueError if anything blocks review.

    for run in selection.runs:  # Failures only, or the example and control.
        if not run.passed:
            print(run.story_id, run.steps[-1].observation)  # Show the failed check.
            continue
        payment = run.focus  # Find today's marked payment.
        assert payment and payment.focus_member  # Passing selections have a focus.
        jo = payment.focus_member  # Identify the marked member.
        balance = payment.after.balances[jo]  # Read her balance after paying.
        print(run.story_id, balance.cents)  # Show the signed amount in cents.
```

The first balance is `-500` cents because Jo still owes $5. The second is `0`.
Looking only at the final balances would hide that difference.

When all stories pass, `ReviewCases` gives you the marked `example` and
optional `control` by name. If any story fails reproducibly, `FailedCases`
contains only the failed runs, in declaration order. Both selections use
the original runs from the verification.

## Showing the comparison

Pass the same verification to
`viewer.render_finding(checked, example=partial, control=full)`. Each
`Interpretation` explains one outcome. The viewer labels the example and
control, opens each at its marked payment and links them in both directions.
Omit `control` for a single example. For reproducible failures,
`viewer.render_finding(checked)` shows the failed stories on their own.

For a custom walkthrough, `viewer.render(*runs)` shows unmarked stories.
Wrap a run in [`viewer.Case`](viewer/_render.py) to add a label. To explain
a marked attempt, pass `guide=viewer.Guide(interpretation=partial)`.
The guide can link to another run with `compare_to`. For an unmarked
story, give the guide a temporary `Focus` from that run's `attempts`.
The original story, its ID and its commentary stay intact.

### Opening a walkthrough on chapters

Pass an optional [`Narrative`](viewer/_chapters.py) to either render function.
Each chapter uses a selected run and opens at its review focus by default.
For a supporting event, set `at` to a `Focus` from that execution. This
keeps the interpretation and comparison at the original review focus.

For example, given the verified payment comparison above and its two
interpretations, use the same objects throughout the walkthrough.

```python
selection = checked.for_review()
assert isinstance(selection, research.ReviewCases) and selection.control is not None
example, control = selection.example, selection.control
story = viewer.Narrative(
    headline="When is Jo settled?",
    chapters=(viewer.Chapter(run=example, title="Two payments", narration="Jo pays $15 today."),),
    comparison=viewer.Chapter(run=control, title="One payment", narration="Jo pays $20 today."),
)
fragment = viewer.render_finding(checked, example=partial, control=full, narrative=story)
```

Use `visual="account"` for a member's before and after, `"members"` for the
Circle's balances, `"payments"` for recorded payments and balances, or
`"plan"` for current suggestions. Use `"plan-change"` to compare each
sender's suggested recipients and amounts before and after an attempt.
The [scheduled payment walkthrough](../../.agents/skills/tabacus-visualize/references/viewer.md#open-a-story-on-chapters)
shows how to separate these suggestions from a bank instruction outside
Tabacus and the later recorded payment.

**Inspect replay** opens the chapter's
event. **Return to story** keeps the reader's place even after exploring
another case. Failed runs bypass the chapters.

Use a receipt only when the story independently establishes who paid and
how much. In [stale-payer-edit](../exploration/findings/stale-payer-edit/finding.md),
the control's marked edit records that bill. Set the chapter's
`visual=viewer.Receipt(expense="delivery", reference=control)` using the
selected control run. To refer to another event, give the receipt its own
`at=viewer.Focus(...)`. Both events must contain the expense in the same
Circle. The reader highlights differences from the receipt and strikes
through any values the chapter's event replaced.

Use the optional `assessment` chapter to weigh the impact, when the situation
could arise, who could notice it and what the evidence leaves uncertain.
In chat, the storyteller can add a verified variation. Leave product options,
tradeoffs and the decision question to the reviewer.

## Starting and completing a finding

A finding’s **name** comes from its folder, without the `WIP-` prefix.
Its **title** comes from `finding.md`. Changing the title preserves the name.

- `research.start(name)` creates or resumes `WIP-<name>/`.
- `research.finding(name)` reads a completed finding from `<name>/`.
- `research.reopen(name)` moves it back to `WIP-<name>/` for editing.
  Its stories and notes stay with it. It leaves review until completion.

To inspect work in place, use `checked = research.read_finding(folder).verify()`.

- **Blockers** in `checked.blockers` identify authoring problems or
  differences between runs. Start with the reported story and step.
  If the second run breaks, `checked.runs` still holds the first results.
- **Failures** in `checked.failures` are unmet expectations. When there
  are no blockers, those failures are reproducible evidence for review.

If a verification check itself raises an unexpected exception, verification
is incomplete. The traceback points to the check that needs investigation.

`research.complete(folder)` verifies the current files and removes the
`WIP-` prefix. The returned verification has the same finding name and
the updated path. Blockers leave the folder in progress. See the
[finding guide](../exploration/writing-findings.md).

## Further reading

- [Exploration and review](../exploration/README.md)
- [Inspecting a recorded moment](../casebook/README.md#inspecting-a-recorded-moment)
- [Building a walkthrough](../../.agents/skills/tabacus-visualize/references/viewer.md)
- [Development checks](../README.md#run-from-this-directory) and [viewer tests](viewer/tests/viewer.test.cjs)
  (`node --test tabacus_tools/viewer/tests/viewer.test.cjs` from `spec/` with Node 20+)
