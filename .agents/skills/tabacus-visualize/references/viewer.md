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

## Explain a finding's review focus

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
notes = dict(
    example=viewer.Interpretation(
        question="Why does Cy now owe Dev $100?",
        explanation=(
            "Ana paid Cy while Bo's bank payment was pending. The plan used "
            "recorded balances. When Bo also pays Cy, Cy has $100 too much."
        ),
        takeaway="Cy has the full ticket cost back and still needs to pass $100 on to Dev.",
    ),
    control=viewer.Interpretation(
        question="Why is Cy settled here?",
        explanation=(
            "Ana paid Dev instead. Cy was still owed $100 when Bo's bank sent the remaining $100."
        ),
        takeaway="Cy can keep the full payment. Nobody needs to forward money.",
    ),
)
fragment = viewer.render_finding(checked, **notes)
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

## Open a story on chapters

For [$tabacus-story](../../tabacus-story/SKILL.md), replace the render call
above with the following on the passing path. Keep the same `checked` and
`notes` in memory. Only write the resulting fragment once.

```python
selection = checked.for_review()
assert isinstance(selection, research.ReviewCases) and selection.control is not None
example, control = selection.example, selection.control
forward = next(
    step for step in example.attempts
    if "forward" not in step.before.payments and "forward" in step.after.payments
)
cy = forward.after.payments["forward"].sender
story = viewer.Narrative(
    headline="Why does Cy have to send $100 on to Dev?",
    chapters=(
        viewer.Chapter(
            run=example, label="Bo pays", title="Two payments reach Cy",
            narration=(
                "Cy paid $200 for Bo’s tickets. Bo sent him half and scheduled the rest. "
                "Ana paid Cy $100 for her ticket before Bo’s bank sent the other $100."
            ),
            caption="Dev paid for Ana’s ticket. He is still owed $100.",
            visual="plan",
        ),
        viewer.Chapter(
            run=example, at=viewer.Focus(step=forward, member=cy),
            label="Cy pays", title="Cy forwards the extra $100",
            narration="Cy sends Dev the extra money. Now all four friends are settled.",
            visual="payments",
        ),
    ),
    comparison=viewer.Chapter(
        run=control, label="Compare", title="Ana pays Dev instead",
        narration="Bo’s bank sends Cy the same $100. Everyone settles without Cy sending money.",
        visual="members",
    ),
    assessment=viewer.Chapter(
        run=example, label="Assessment", title="One extra transfer",
        narration=(
            "Cy can see the new debt when Bo’s payment is recorded. "
            "Forwarding it works here because Cy can act right away."
        ),
        caption=(
            "The bank instruction is part of the story. The replay cannot tell us "
            "whether Ana knew about it or how often this happens."
        ),
    ),
)
fragment = viewer.render_finding(checked, **notes, narrative=story)
```

Omit `comparison` and the control note for a single example. For accepted
stories or custom cases use `viewer.render(*cases, narrative=story)`.
A chapter defaults to the case's focus. For an unmarked case or a supporting
event, use `at=viewer.Focus(step=attempt, member=member)` from the selected
run and Circle. Setup and rejected attempts count. Never use a check,
an event number or a step from a fresh execution.

Use `"account"` (default) for a member's before and after, `"members"` for
balances, `"payments"` for recorded transfers or `"plan"` for suggestions.
Use [a receipt comparison](../../../../spec/tabacus_tools/README.md#opening-a-walkthrough-on-chapters)
only when the scenario independently establishes the real payer and total.
Point `viewer.Receipt(expense=key, reference=run)` at a selected run whose
focus shows that bill, or add its own `at`. The same expense must exist in
the same Circle at both events. A control alone cannot establish reality.

Inspect a supporting chapter and check its member, Circle and event.
Visit the marked action, expand its interpretation, compare both ways when
available and return. The originating chapter should still be selected.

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
        guide=viewer.Guide(
            focus=viewer.Focus(step=payment, member=jo),
            interpretation=viewer.Interpretation(
                question="Why does Jo still owe $150?",
                explanation="Her $250 payment covered part of her $400 share.",
                takeaway="The outstanding balance is what remains to be paid.",
            ),
        ),
    )
)
```

## Compare cases

For an authored focus, omit the guide's temporary focus. Across findings,
select the runs with `checked.for_review().runs` on each verification. Keep
those exact objects. Pass each once, with a label that explains the
difference. For example, given two marked runs and their interpretations
you can link them in both directions.

```python
fragment = viewer.render(
    viewer.Case(left, label="Pay today", guide=viewer.Guide(interpretation=today, compare_to=right)),
    viewer.Case(right, label="Pay tomorrow", guide=viewer.Guide(interpretation=tomorrow, compare_to=left)),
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
