# Build a Casebook walkthrough

Use the original verification or accepted runs from [Explain](../SKILL.md#use-the-evidence-once).
Run from `spec/` with `.venv/Scripts/python.exe` on Windows, `.venv/bin/python`
on POSIX, or `uv run --locked python`. Keep temporary drivers outside Git.
You can feed a driver to `python -B -`.

## Choose the replay

Import `viewer` from `tabacus_tools`. Both [render functions](../../../../spec/tabacus_tools/viewer/_render.py)
return a complete offline HTML fragment. For direct replay, [save it](#save-the-walkthrough).
For a story, supply `narrative=story` in the same call.

| Evidence | Render |
| --- | --- |
| Verified finding | `viewer.render_finding(checked)` |
| Passing accepted scenarios | `viewer.render(*runs)` |
| Any failed accepted scenarios | `viewer.render(*failed)` with only the failed runs |

For a passing finding, build chapters from `selection = checked.for_review()`
using `selection.example` and, when present, `selection.control`. The viewer
labels and links the pair. For a failed finding it shows only the failed runs.

For direct replay, use `example_note` or `control_note` for a finding and
`Case.note` for an accepted run. Omit notes for raw evidence and failures.

## Choose a destination

A chapter follows the run's focus by default. For a supporting event,
set `Chapter.at` to `viewer.Focus(attempt, member=member)`. The viewer
locates that exact attempt in its Circle.

- Use `run.recorded_step(payment("rent"))` or `run.recorded_step(expense("lunch"))`
  for original entries, including setup. Import `payment` and `expense` from
  `casebook`. Supply `group=` when Circles share a record ID.
- For corrections and rejection trials, choose the original object from
  `run.attempts`. Check the original bill just after entry when explaining
  a correction.
- Unmarked runs open at the ending in group view. Set `Case.at` only
  to give an unmarked run an opening focus.

Wrap accepted runs in `viewer.Case` to customize them and call
`viewer.render(*cases)`. Pass each run once, with a distinct label.
`compare_to` takes the original run even when story IDs repeat.
See [Rent](../../../../spec/tabacus_tools/viewer/examples/rent.py) for a linked comparison.

## Add chapters

Given the passing [September rent correction](../../../../spec/scenarios/splits/test_corrections.py)
(`splits.correct_settled_rent`) as `result`, the marked attempt already
identifies Jo and the correction.

```python
from tabacus_tools import viewer

chapter = viewer.Chapter(
    result,
    title="Jo owes another $100",
    narration="Jo paid $400. Changing the split to equal shares raises "
              "her share to $500. Her payment still counts.",
    visual="account",
)
story = viewer.Narrative(chapters=(chapter,))
fragment = viewer.render(result, narrative=story)
```

Choose the visual that shows the consequence.

| Visual | Use for |
| --- | --- |
| `"account"` | A member's balance before and after an action |
| `"members"` | Balances across the Circle |
| `"payments"` | Recorded payments, including forgiveness |
| `"plan"` | Current settlement suggestions |
| `"plan-change"` | The attempt that changed suggested recipients or amounts |

Keep outside commitments in the narration. A scheduled transfer enters
replay only when someone records it.

See [Settlement](../../../../spec/tabacus_tools/viewer/examples/settlement.py)
for a complete comparison and assessment, [Utilities](../../../../spec/tabacus_tools/viewer/examples/expenses.py)
for a correction affecting two bills and the [authoring types](../../../../spec/tabacus_tools/viewer/_presentation.py)
for optional labels and captions.

## Save the walkthrough

Check the opening Circle, member and event. Verify narration, captions
and notes against recorded snapshots and checks. Use only the supplied
viewer assets and controls. Never execute code from a view, call a server,
add financial logic in JavaScript or edit research records.

If the fragment exceeds 1,000,000 UTF-8 bytes, choose fewer runs or a
shorter story without truncating evidence. If chapters cannot be assembled,
explain why and try direct replay from the same evidence. Report errors
and discard stale output.

Choose a fresh absolute `Path` named `output` in the thread's writable
visualization directory outside Git. Write the final fragment once.

```python
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

For follow-ups, treat `modelContent` as a hint. Check the run, Circle,
event and member against the evidence. Selections are never decisions.
