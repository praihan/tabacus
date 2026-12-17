# Build a Casebook walkthrough

Use the project's Python from `spec/`.

For a temporary driver elsewhere, feed its contents to `python -B -` on
standard input from that directory.

Choose a fresh absolute `Path` named `output` in the thread's visualization
directory. Use wide mode.

## Start with recorded evidence

Reuse recorded results from review or storytelling whenever available.
Keep them in the same Python execution through rendering.

Choose the entry point that matches the evidence you have.

| Evidence | Entry point |
| --- | --- |
| Accepted scenarios | `replay.run_scenarios(*ids)` |
| Completed finding | `research.finding(name).verify()` |
| Finding folder | `research.read_finding(folder).verify()` |

The following walkthrough uses the
[accepted settlement scenarios](../../../../spec/scenarios/settlement/test_plans.py)
involving Ana's coffee and Bo's lunch.

## Show accepted scenarios

```python
from casebook.reporting import render_failure
from tabacus_tools import replay, viewer

# Load the two accepted stories in presentation order.
half, part = replay.run_scenarios(
    "settlement.half_payment_changes_both_recipients",
    "settlement.below_half_keeps_recipients",
)

# Inspect failures before adding interpretations or chapters.
failed = [run for run in (half, part) if not run.passed]
for run in failed:
    print(render_failure(run))

# Produce a factual replay from the recorded evidence.
fragment = viewer.render(half, part)
```

If either story fails, preserve the failure and present it directly.
Continue to the guided walkthrough only when both stories pass.

## Guide an unmarked story

The accepted lunch stories have no authored focus. Choose the payment
that creates the contrast and show it from Ana's perspective.

Use the exact attempt object from the corresponding run.

```python
from scenarios.settlement.test_plans import ana


def at_payment(run, key):
    attempt = next(
        step
        for step in run.attempts
        if key not in step.before.payments and key in step.after.payments
    )
    return viewer.Focus(step=attempt, member=ana)
```

The viewer derives the Circle and timeline position from the attempt.

For an authored focus, omit the guide's temporary `focus`. Keep the
original Casebook annotation intact.

## Explain the review focus

An interpretation supplies a question, an explanation grounded in the
rules and a practical takeaway.

Make the example and control complementary.

```python
switch = viewer.Interpretation(
    question="Why is Ana now asked to pay Cy?",
    explanation="Two plans tie. Ana comes first by member ID and Cy has the lower recipient ID.",
    takeaway="Ana still owes $10. Only her suggested recipient changed.",
)

same = viewer.Interpretation(
    question="Why is Ana still asked to pay Dev?",
    explanation="Bo owes $11. Only the original pairing settles everyone in two transfers.",
    takeaway="Ana can follow the original suggestion.",
)
```

Keep interpretations separate from the scenario author's commentary.
Verify each explanation against the recorded before and after snapshots.

## Compare cases

Pass each run once. Provide distinct labels and link each guide to the
actual target run.

```python
cases = (
    viewer.Case(
        half,
        label="Bo pays $10",
        guide=viewer.Guide(
            focus=at_payment(half, "half"),
            interpretation=switch,
            compare_to=part,
        ),
    ),
    viewer.Case(
        part,
        label="Bo pays $9",
        guide=viewer.Guide(
            focus=at_payment(part, "part"),
            interpretation=same,
            compare_to=half,
        ),
    ),
)

fragment = viewer.render(*cases, title="Who gets Ana's $10?")
```

The viewer assigns navigation IDs, even when stories from different
findings share local IDs.

Keep the same `source` across related versions of a walkthrough when you
want to restore a saved selection.

A comparison link opens the target's focus directly. A failed run opens
at its failure. Recheck interpretations whenever the action or outcome
changes.

## Open a story on chapters

For [$tabacus-story](../../tabacus-story/SKILL.md), add a temporary
narrative using the same selected runs.

Each chapter identifies a recorded moment. A chapter can follow the
case's focus or point to a supporting event.

For this example, begin when Cy records the lunch bill.

```python
lunch = next(
    step
    for step in half.attempts
    if "lunch" not in step.before.expenses and "lunch" in step.after.expenses
)
```

Build the narrative.

```python
story = viewer.Narrative(
    headline="Who gets Ana's $10?",
    chapters=(
        viewer.Chapter(
            run=half,
            at=viewer.Focus(step=lunch, member=ana),
            label="Two bills",
            title="Ana owes $10 for coffee",
            narration="Dev paid for Ana's coffee. Cy covered Bo's $20 lunch.",
            caption="Tabacus suggests Ana pay Dev and Bo pay Cy.",
            visual="plan",
        ),
        viewer.Chapter(
            run=half,
            label="Bo pays",
            title="Ana's suggestion switches to Cy",
            narration=(
                "Bo sends Cy $10. Now both debtors owe $10 and both creditors can collect $10."
            ),
            caption="Either pairing takes two transfers. Member IDs break the tie.",
            visual="plan-change",
        ),
    ),
    comparison=viewer.Chapter(
        run=part,
        label="Compare",
        title="What if Bo sends $9?",
        narration="Bo still owes $11. Ana's suggested recipient stays Dev.",
        visual="plan",
    ),
    assessment=viewer.Chapter(
        run=half,
        label="Assessment",
        title="Ana's balance alone hides the change",
        narration="Ana would need to check the recipient again to follow the new suggestion.",
        caption="The story does not establish whether Ana saw or acted on either suggestion.",
        visual="plan-change",
    ),
)

fragment = viewer.render(*cases, narrative=story)
```

Choose a visual that makes the relevant consequence easy to inspect.

| Visual | Use for |
| --- | --- |
| `"account"` | A member's balance before and after an action |
| `"members"` | Balances across the Circle |
| `"payments"` | Recorded transfers |
| `"plan"` | Current settlement suggestions |
| `"plan-change"` | Changes to suggested recipients and amounts |
| `viewer.Receipt(...)` | Comparing a recorded expense with a known bill |

Use `"plan-change"` at the attempt that changes the suggestions.

Keep outside commitments in the narration. A scheduled transfer enters
the replay only when someone records it.

### Comparing a receipt

Use a [receipt comparison](../../../../spec/tabacus_tools/viewer/_chapters.py)
only when the scenario independently establishes the real payer and total.

Point `viewer.Receipt(expense=key, reference=run)` at a selected run whose
focus shows that bill, or supply its own `at`.

The same expense must exist in the same Circle at both events. A control
alone cannot establish reality.

## Show a finding

Reuse the verification from review. For standalone rendering, supply the
name of a current completed finding.

```python
from tabacus_tools import research, viewer

# Supply the selected finding's name.
checked = research.finding(name).verify()

# Diagnose blockers before selecting evidence.
for issue in checked.blockers:
    print(issue.kind, issue.message)
```

If verification is blocked, explain the problem and stop rendering that finding.

Otherwise inspect the selected evidence.

```python
selection = checked.for_review()

for result in selection.runs:
    print(result.story_id, result.passed, result.focus)
```

For reproducible failures, use the factual replay directly.

```python
fragment = viewer.render_finding(checked)
```

For passing evidence, inspect the marked attempts and write interpretations
specific to those observations.

Given `example_note` and an optional `control_note`, render the finding.

```python
fragment = viewer.render_finding(
    checked,
    example=example_note,
    control=control_note,
)
```

Supply `None` or omit `control` when the finding has no control. The viewer
supplies labels and comparison links.

For a narrated finding, construct chapters from the exact runs in
`selection.runs` and add `narrative=story` to the same render call.

A supporting chapter may select a different event without changing the
story's authored review focus.

## Save and inspect the walkthrough

Write the final fragment once to the prepared output path.

```python
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

Check the resulting walkthrough before presenting it.

- Verify the opening member, Circle and event.
- Expand the AI interpretation at each passing review focus.
- Follow comparison links in both directions.
- Confirm that figures agree with the recorded results.
- For a chapter walkthrough, use **Inspect replay** and **Return to story** at both the cause and consequence.
- Confirm that returning restores the originating chapter.

## Recreate the rent walkthrough

The [rent walkthrough](../../../../spec/tabacus_tools/viewer/examples/rent.py)
demonstrates a comparison involving three accepted scenarios with authored focuses.

Run it from `spec/` with a fresh absolute output path.

```console
python -B -m tabacus_tools.viewer.examples.rent "/absolute/path/to/rent.html"
```

The correction occurs at different points in the two payment histories.
The third case demonstrates a rejected correction involving a nonmember.

See the [viewer implementation](../../../../spec/tabacus_tools/viewer/) and
[development checks](../../../../spec/README.md#development) for maintenance.
