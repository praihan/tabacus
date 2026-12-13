# Build a Casebook walkthrough

Use the project's Python from `spec/`. For a temporary driver elsewhere,
feed its contents to `python -B -` on standard input from that directory.
Choose a fresh absolute `Path` named `output` in the thread's visualization
directory and use wide mode.

## Show executed results

Reuse results from the review whenever available. Otherwise, select a
numbered item with `catalog.run_finding(2)` or request accepted story IDs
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

For finding 002, check the declarations, member IDs and event numbers
before adding guidance. Check each result as above. When a run fails,
omit guidance for unreachable events so the viewer can show the failure.

```python
from tabacus_tools import catalog, viewer

runs = catalog.run_finding(2)
half, below, full, original = runs
note = viewer.Interpretation(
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
fragment = viewer.render(
    runs,
    source="002",
    title="Coffee and lunch",
    labels=("Half of lunch", "One dollar less", "Lunch paid in full", "Ana uses the first plan"),
    focus={
        half.story_id: viewer.Focus(event=3, member_id=1, interpretation=note),
        below.story_id: viewer.Focus(event=3, member_id=1),
        full.story_id: viewer.Focus(event=3, member_id=1),
        original.story_id: viewer.Focus(event=3, member_id=1),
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
