# Build a Casebook walkthrough

Use the project's Python from `spec/`. For a temporary driver elsewhere,
feed its contents to `python -B -` on standard input from that directory.
Choose a fresh absolute `Path` named `output` in the thread's visualization
directory and use wide mode.

## Show executed results

Reuse results from the review whenever available. Otherwise, select a
numbered item with `catalog.run_finding(8)` or request accepted story IDs
in the order you want them to appear. Inspect the returned steps directly.

```python
from tabacus_tools import catalog, viewer

runs = catalog.run_scenarios("splits.correct_settled_rent")
for result in runs:
    if not result.passed:
        failed = result.steps[-1]
        print(failed.location, failed.step, failed.observation)

fragment = viewer.render(runs)
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

## Guide a review

For finding 008, check the saved events and members against the replays.
The example and control each need a note. Use their story IDs so the
notes stay with the correct cases even if the runs arrive in another order.

```python
from tabacus_tools import catalog, research, viewer

item = research.read_index().finding(8)
runs = catalog.run_finding(item.number)
assert item.control is not None
refreshed, direct = item.example.story_id, item.control.story_id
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

A failed run takes priority over the notes. When a record selects just
the ending of a story, omit that story from `notes`. For a custom
selection, pass `viewer.Focus(event=5, member_id=3, interpretation=notes[refreshed])`
as the value for `refreshed` in the `focus` mapping to `viewer.render`.

Use the original source identifier for related variations. Each run needs a
distinct story ID. `Focus` uses a one-based **local** event number, including
fixture actions and rejected attempts. Checks on a snapshot add no events.
Supply `group_key` when a story names its Circles. Each focus needs a note
about that one event. Its prose is plain text. The supporting table or
pair of plans is computed from the recorded facts.

A selected focus maps to the next case’s focus. Other selections follow the
ending or the same action number, capped at the last available event. A
comparison link opens the target’s focus directly. Without guidance the
viewer opens at the end and chooses a member from the observed changes.
A failed run opens on its failure. Check any authored notes against fresh
results when a declaration changes. Validation can catch a missing event,
but cannot tell whether an existing event still means the same thing.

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
