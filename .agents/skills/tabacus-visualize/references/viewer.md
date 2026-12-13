# Maintaining the Casebook viewer

The skill generates a read-only fragment from executed stories. The same
template handles a single accepted scenario, every variation of a finding,
or an experiment already run in a review. There is no server or build step.

## Recreate the rent walkthrough

Run [the example](../examples/rent.py) from `spec/` with the spec environment
on the import path. Replace the output with a new, absolute path in the
thread’s visualization directory. The example refuses to overwrite a file.

```powershell
$env:PYTHONPATH = (Get-Location).Path
.venv/Scripts/python.exe -B ../.agents/skills/tabacus-visualize/examples/rent.py "C:/absolute/output/rent.html"
```

On POSIX, run `PYTHONPATH=. .venv/bin/python -B ../.agents/skills/tabacus-visualize/examples/rent.py /absolute/output/rent.html`.

The same correction occurs at event four or six depending on whether the
October agreement and bill have already been entered. The third case tries
to include a nonmember. The three cases share the renderer and the layout.
Only the example knows the scenario IDs and the explanation for Jo.

## Guide a review

Use `exploration.replay.run_source` for a numbered item or an exact accepted
scenario ID. Reuse `RunResult` values when an experiment has already executed.
For a simple walkthrough the following is sufficient. Set `output` to a new
absolute `Path` outside the checkout.

```python
from casebook.reporting import render_failure
from exploration import replay
from exploration.evidence import capture
from exploration.viewer import render

source = "splits.correct_settled_rent"
runs = replay.run_source(source)
for result in runs:
    print(result.title if result.passed else render_failure(result))

fragment = render(source, [capture(result) for result in runs])
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

Here is a complete example for finding 002. Set `output` to a fresh absolute
`Path` as above. Read the declarations first and check that the order, member
IDs and event numbers still match the question.

```python
from casebook.reporting import render_failure
from exploration import replay
from exploration.evidence import capture
from exploration.viewer import Focus, Interpretation, render

runs = replay.run_source("002")
for result in runs:
    print(result.title if result.passed else render_failure(result))

half, below, full, original = runs
note = Interpretation(
    question="Why did Ana’s recipient change?",
    explanation=(
        "Ana’s coffee still costs her the same amount. Bo’s partial payment "
        "leaves two people owing the same amount. The new plan pairs them "
        "with different recipients, even though Ana had no share of lunch."
    ),
    takeaway=(
        "Someone following the earlier suggestion might reasonably wonder "
        "whether it still works. The longer case tests that exact payment."
    ),
    compare_to=original.story_id,
)
fragment = render(
    "002",
    [capture(result) for result in runs],
    title="Coffee and lunch",
    labels=("Half of lunch", "One dollar less", "Lunch paid in full", "Ana uses the first plan"),
    focus={
        half.story_id: Focus(event=3, member_id=1, interpretation=note),
        below.story_id: Focus(event=3, member_id=1),
        full.story_id: Focus(event=3, member_id=1),
        original.story_id: Focus(event=3, member_id=1),
    },
)
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

Use the original source identifier for related variations. Each run needs a
distinct story ID. `Focus` uses a one-based **local** event number, including
fixture actions and rejected attempts. Checks on a snapshot add no events.
Supply `group_key` when a story names its Circles. A note is optional and
belongs to that one event. Its prose is plain text. The supporting table or
pair of plans is computed from the recorded facts.

A selected focus maps to the next case’s focus. Other selections follow the
ending or the same action number, capped at the last available event. A
comparison link opens the target’s focus directly. Without guidance the
viewer opens at the end and chooses a member from the observed changes.
A failed run opens on its failure. Check any authored notes against fresh
results when a declaration changes. Validation can catch a missing event,
but cannot tell whether an existing event still means the same thing.

## Where changes belong

| Responsibility | Source |
| --- | --- |
| Resolve a number or accepted ID and execute trusted declarations | [replay.py](../../../../spec/exploration/replay.py) |
| Serialize [RunResult](../../../../spec/casebook/results.py) into local snapshot indices and tagged records | [evidence.py](../../../../spec/exploration/evidence.py) |
| Validate focus and links, then embed escaped data and readable assets | [viewer.py](../../../../spec/exploration/viewer.py) |
| Define semantic regions, native controls and scoped light/dark layouts | [viewer.html](../assets/viewer.html) and [viewer.css](../assets/viewer.css) |
| Validate snapshot continuity and preserve execution order | [timeline.js](../assets/timeline.js) |
| Choose a member and describe balance, share and payment changes | [changes.js](../assets/changes.js) |
| Render the comparison and optional interpretation | [summary.js](../assets/summary.js) |
| Build historical receipts independently of the current selection | [history.js](../assets/history.js) |
| Render expenses, payments, named splits and members | [views.js](../assets/views.js) |
| Explain assertions, failures and rejected attempts | [checks.js](../assets/checks.js) |
| Own selection, navigation, disclosure and host bookmarks | [viewer.js](../assets/viewer.js) |

## Invariants worth preserving

- Each Circle has its own starting snapshot. Keep steps in runner order,
  including equal timestamps. Every step starts where the previous local
  one ended. The final local index must match Casebook’s final snapshot.
- The runner’s `after` index determines the committed ledger. A trial under
  `rejects` can observe acceptance and still leave the ledger untouched.
  Keep names from attempted edits separate from founding membership.
- Amounts are integer cents. Charts display recorded shares or relative
  weights. Rounded percentages never drive financial calculations. Show all
  suggested transfers, including multiple payments for one sender.
- Preserve calendar days and UTC instants separately. A payment’s recorder
  can be someone other than its sender. An earlier receipt must keep the
  allocation seen at that event.
- Only checked-in scripts execute. Story text, identifiers and AI notes
  travel in an escaped inert template. Insert them with DOM text nodes.
  The host bookmark contains only selections. Validate it against the
  current run and never write it back while restoring.
- When extending Casebook, add the corresponding action receipt and label or
  semantic check formatter. Preserve expected and observed values on failure.
  Keep case-specific presentation in the driver.

## Verify changes

From `spec/`, run `python -B -m pytest`, `ruff check exploration` and
`ty check exploration` using the project environment. From the checkout
root, run `node --test .agents/skills/tabacus-visualize/tests/timeline.test.cjs`
with Node 20 or newer. The tests require no npm dependencies.

Preview the rent example and finding 002 in wide mode. Check a narrow screen,
keyboard navigation, both themes, and the initially closed debug toolbox.
In 001 inspect the cabin receipt before and after the correction. Confirm
the earlier receipt retains its original shares. Use
`groups.same_expense_id_in_two_circles` to verify the independent ledgers.
