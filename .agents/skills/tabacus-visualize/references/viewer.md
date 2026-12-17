# Build a Casebook walkthrough

Use the project's Python from `spec/`. For a temporary driver elsewhere,
feed its contents to `python -B -` on standard input from that directory.
Choose a fresh absolute `Path` named `output` in the thread's visualization
directory and use wide mode.

## Show executed results

Reuse results from the review whenever available. Otherwise, select a
numbered item with `research.finding(8).replay()` or request accepted story IDs
in the order you want them to appear. Inspect the returned steps directly.

```python
from tabacus_tools import replay, viewer

runs = replay.run_scenarios("payments.partial_rent")
for result in runs:
    if not result.passed:
        failed = result.steps[-1]
        print(failed.location, failed.step, failed.observation)

fragment = viewer.render(runs)
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

## Guide a review

For finding 008, inspect `result.focus` and `result.focus.focus_member`.
The example and control each need a note. Use their story IDs so the
notes stay with the correct cases even if the runs arrive in another order.

```python
from tabacus_tools import research, viewer

item = research.finding(8)
runs = item.replay()
assert item.control is not None
refreshed, direct = item.example, item.control
notes = {
    refreshed: viewer.Interpretation(
        question="Why does Cy now owe Dev $100?",
        explanation=(
            "Ana paid Cy while Bo's bank payment was pending. The plan used "
            "recorded balances. When Bo also pays Cy, Cy has $100 too much."
        ),
        takeaway="Check for transfers already scheduled before following a new plan.",
        compare_to=direct,
    ),
    direct: viewer.Interpretation(
        question="Why is Cy settled here?",
        explanation=(
            "Ana paid Dev instead. Cy was still owed $100 when Bo's bank "
            "sent the remaining $100."
        ),
        takeaway="The same scheduled payment now settles everyone.",
        compare_to=refreshed,
    ),
}
fragment = viewer.render_finding(item, runs, interpretations=notes)
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

A failed run takes priority over notes. A successful research example or
control must have a Casebook focus. If it is missing, report the problem.
Inspect the marked step's `commentary`, `before`, `after` and `observation`.
Check related notes on the other steps. The viewer shows this commentary
separately from the AI interpretation.

For a walkthrough spanning multiple findings, call
`item.for_review(runs, qualify=True)` separately on each set of results.
Concatenate the selections for `viewer.render`. Use the returned `story_id`
values in the notes and in `compare_to`. The number prefix keeps identical
local story IDs distinct.

For accepted stories with a focus, pass `interpretations=notes` to
`viewer.render`, as in the rent walkthrough. Only unmarked stories can
take a custom `viewer.Focus` through the `focus` argument. For that temporary
selection count attempted actions from one within the selected Circle,
including setup and rejection trials. Supply `group_key` for named Circles.
Keep the same source identifier across related variations.

A selected focus maps to the next case’s focus. Other selections follow the
ending or the same action number, capped at the last available event. A
comparison link opens the target’s focus directly. Without guidance the
viewer opens at the end and chooses a member from the observed changes.
A failed run opens on its failure. Recheck the interpretation when the
action or outcome changes.

## Recreate the rent walkthrough

Run [the example](../../../../spec/tabacus_tools/viewer/examples/rent.py)
from `spec/`. Substitute a fresh absolute output path. The example refuses
to overwrite a file.

```console
python -B -m tabacus_tools.viewer.examples.rent "/absolute/path/to/rent.html"
```

The correction occurs at event four or six depending on whether the October
agreement and bill have already been entered. The third case tries to
include a nonmember. All three use the same viewer. See the
[maintenance guide](../../../../spec/tabacus_tools/README.md) for the
renderer, assets and tests.
