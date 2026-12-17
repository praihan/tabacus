# Build a Casebook walkthrough

Use the project's Python from `spec/`. For a temporary driver elsewhere,
feed its contents to `python -B -` on standard input from that directory.
Choose a fresh absolute `Path` named `output` in the thread's visualization
directory and use wide mode.

## Show accepted scenarios

Reuse recorded results from the review when available. Otherwise request
accepted story IDs in the order you want them to appear.

```python
from tabacus_tools import replay, viewer

runs = replay.run_scenarios("payments.partial_rent")
for result in runs:
    if not result.passed:
        failed = result.steps[-1]
        print(failed.location, failed.step, failed.observation)

fragment = viewer.render(*runs)
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

## Guide a review

Reuse the verification from review. This standalone example verifies
the [scheduled payment finding](../../../../spec/exploration/findings/scheduled-payment/finding.md).
Inspect `checked.for_review()` before writing interpretations. Blockers
prevent rendering. For reproducible failures, use
`viewer.render_finding(checked)` without notes.

Inspect each `result.focus`, the selected member and the snapshots before
and after the attempt. Keep Casebook commentary separate from the AI
interpretation. Give each interpretation its role in the finding. Omit
`control` for a single example. The viewer links a pair automatically.

```python
from tabacus_tools import research, viewer

checked = research.finding("scheduled-payment").verify()
fragment = viewer.render_finding(
    checked,
    example=viewer.Interpretation(
        question="Why does Cy now owe Dev $100?",
        explanation=(
            "Ana paid Cy while Bo's bank payment was pending. The plan used "
            "recorded balances. When Bo also pays Cy, Cy has $100 too much."
        ),
        takeaway="Check for transfers already scheduled before following a new plan.",
    ),
    control=viewer.Interpretation(
        question="Why is Cy settled here?",
        explanation=(
            "Ana paid Dev instead. Cy was still owed $100 when Bo's bank sent the remaining $100."
        ),
        takeaway="The same scheduled payment now settles everyone.",
    ),
)
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

## Guide an unmarked story

A temporary focus takes an attempted action from this execution and a
member of its Circle. The viewer finds the timeline position. A balance
check is attached to an attempt and cannot be selected separately.

```python
from tabacus_tools import replay, viewer

(run,) = replay.run_scenarios("payments.partial_rent")
payment = next(step for step in run.attempts if "part-rent" in step.after.payments)
jo = payment.after.payments["part-rent"].sender
fragment = viewer.render(
    viewer.Case(
        run,
        focus=viewer.Focus(step=payment, member=jo),
        interpretation=viewer.Interpretation(
            question="Why does Jo still owe $150?",
            explanation="Her $250 payment covered part of her $400 share.",
            takeaway="The outstanding balance is what remains to be paid.",
        ),
    )
)
```

## Compare cases

For an authored focus, pass the interpretation alone. Across findings,
select the runs with `checked.for_review()` on each verification. Keep
those exact objects. Pass each once, with a label that explains the
difference. For example, given two marked runs and their interpretations
you can link them in both directions.

```python
fragment = viewer.render(
    viewer.Case(left, label="Pay today", interpretation=today, compare_to=right),
    viewer.Case(right, label="Pay tomorrow", interpretation=tomorrow, compare_to=left),
    title="When should Jo pay?",
)
```

The viewer assigns navigation IDs, even when the stories have identical
local IDs. Keep the same `source` across related versions of a walkthrough
when you want to restore a saved selection.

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
