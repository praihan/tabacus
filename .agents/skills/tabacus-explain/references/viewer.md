# Build a Casebook walkthrough

Run from `spec/` with `.venv/Scripts/python.exe` on Windows, `.venv/bin/python`
on POSIX, or `uv run --locked python`. Keep temporary drivers outside Git.
Feed them to `python -B -` from that directory. Reuse any verification or
accepted runs already in memory.

Use the [viewer API](../../../../spec/tabacus_tools/viewer/__init__.py).
The [authoring types](../../../../spec/tabacus_tools/viewer/_presentation.py)
take the original [Casebook results](../../../../spec/casebook/results.py).
Both [render functions](../../../../spec/tabacus_tools/viewer/_render.py)
produce a complete offline fragment with the same controls.

Choose a [finding](#show-a-finding) or [accepted scenarios](#show-accepted-scenarios).
For a story, [add chapters](#open-a-story-on-chapters) to that same replay.
[Check the result](#save-and-inspect-the-walkthrough) in either mode.

## Show a finding

Reuse `checked` from review. For a standalone request, set
`checked = research.finding(name).verify()` using the selected name, or
use `research.read_finding(folder).verify()` for a completed folder.

```python
from casebook import RecordedAction
from casebook.reporting import render_failure
from tabacus_tools import research, viewer

# Report blockers and stop before selecting evidence.
if checked.blockers:
    for issue in checked.blockers:
        print(issue.kind, issue.message)
    raise SystemExit(1)

selection = checked.for_review()
for run in selection.runs:
    if not run.passed:
        print(render_failure(run))
        continue
    point = run.focus
    if point is None:
        print(run.story_id, "No marked attempt")
        continue
    where = point.location
    member = next(m for m in point.after.balances if m == point.focus_member)
    edit = point.step if isinstance(point.step, RecordedAction) else point.step.attempt
    circle = point.after.name
    if where.group_key is not None:
        circle += f" ({where.group_key})"
    print(f"{run.story_id} · {where.phase} step {where.number} · {circle}")
    print(f"{member.name} (ID {member.id}) · {type(edit.action).__name__} by {edit.recorder.name}")
```

Use the step location to find the action in its fixture or scenario.
Viewer event numbers count attempts within the selected Circle, including
setup and rejections. Use the original attempt object for a destination.

For `research.FailedCases`, use `fragment = viewer.render_finding(checked)`
to show just the failed runs at their failures. The same call presents
passing evidence with its recorded focuses and comparison links when
the reader wants a replay without notes.

For `research.ReviewCases`, write an [interpretation](#explain-the-review-focus)
for `selection.example` and one for `selection.control` if present.
Omit `control_note` or pass `None` for a single example.

```python
fragment = viewer.render_finding(
    checked,
    example_note=example_note,
    control_note=control_note,
)
```

For a story, build chapters from these exact runs and add `narrative=story`
to the render call. The viewer supplies labels and links both ways for a pair.

## Show accepted scenarios

The following example uses the [accepted settlement scenarios](../../../../spec/scenarios/settlement/test_plans.py)
involving Ana's coffee and Bo's lunch.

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
fragment = viewer.render(*failed) if failed else viewer.render(half, part)
```

If either story fails, preserve the failure and present it directly.
Continue to the guided walkthrough only when both stories pass.

## Choose a focus for an unmarked story

A plain run opens at its authored focus or the ending. For an authored
focus, use `viewer.Case(run, interpretation=note)` and omit `at`.
For an unmarked story, choose the attempt and a member of its Circle.
Use `recorded_step()` to find the original charge or payment, including
setup. Supply `group=` when Circles share an ID. For corrections and
rejected actions, choose the relevant attempt from `run.attempts`.

```python
from casebook import expense, payment
from scenarios.settlement.test_plans import ana

# Locate Bo's payment in each run.
half_payment = half.recorded_step(payment("half"))
part_payment = part.recorded_step(payment("part"))
```

## Explain the review focus

Tie each interpretation to the recorded change. Make the two explanations
complementary and avoid repeating the author's Casebook commentary.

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

## Compare cases

For a custom comparison, take accepted runs or the exact runs from each
finding's `checked.for_review().runs`. Pass each once in menu order with a
distinct label. Set `compare_to` to the target run, even across shared
story IDs. For raw comparisons omit `interpretation` and keep the links.

```python
cases = (
    viewer.Case(
        half,
        label="Bo pays $10",
        at=viewer.Focus(half_payment, member=ana),
        interpretation=switch,
        compare_to=part,
    ),
    viewer.Case(
        part,
        label="Bo pays $9",
        at=viewer.Focus(part_payment, member=ana),
        interpretation=same,
        compare_to=half,
    ),
)

title = "Who gets Ana's $10?"
fragment = viewer.render(*cases, title=title)
```

Keep the same `source` across related versions to restore a saved selection.
Give the comparison a short shared title.

## Open a story on chapters

A chapter defaults to the case's focus. Use `at` for a supporting event
without changing the review focus. Begin here when Cy records lunch.

```python
lunch = half.recorded_step(expense("lunch"))

story = viewer.Narrative(
    chapters=(
        viewer.Chapter(
            half,
            at=viewer.Focus(lunch, member=ana),
            label="Two bills",
            title="Ana owes $10 for coffee",
            narration="Dev paid for Ana's coffee. Cy covered Bo's $20 lunch.",
            caption="Tabacus suggests Ana pay Dev and Bo pay Cy.",
            visual="plan",
        ),
        viewer.Chapter(
            half,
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
        part,
        title="What if Bo sends $9?",
        narration="Bo still owes $11. Ana's suggested recipient stays Dev.",
        visual="plan",
    ),
    assessment=viewer.Chapter(
        half,
        title="Ana's balance alone hides the change",
        narration="Ana would need to check the recipient again to follow the new suggestion.",
        caption="The story does not establish whether Ana saw or acted on either suggestion.",
        visual="plan-change",
    ),
)

fragment = viewer.render(*cases, title=title, narrative=story)
```

The story uses the replay title unless you supply `headline`. Navigation
uses chapter titles, **Compare** and **Assessment** by default. Set `label`
when a shorter tab would help.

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

Use a [receipt comparison](../../../../spec/tabacus_tools/viewer/_presentation.py)
only when the scenario independently establishes the real payer and total.

Point `viewer.Receipt(run, expense=key)` at a selected run whose
focus shows that bill, or supply its own `at`.

The same expense must exist in the same Circle at both events. A control
alone cannot establish reality.

## Save and inspect the walkthrough

Preserve the shared layout, controls, styling and semantic checks.
Keep **What changed?** visible. Use only the supplied viewer assets. Never execute code
from a view, call a server, add financial logic in JavaScript or edit
research records. Selections are never decisions.

If the fragment exceeds 1,000,000 UTF-8 bytes, select fewer runs or a
shorter story that still demonstrates the point. Never truncate evidence.
If chapters cannot be assembled, explain why and try direct replay from
the same evidence. Report errors and discard stale output.

Choose a fresh absolute `Path` named `output` in the thread's writable
visualization directory outside Git. Write the final fragment once.

```python
with output.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(fragment)
```

Check the resulting walkthrough before presenting it.

- Verify the opening member, Circle and event.
- Expand each AI interpretation and check it against the marked event.
- Follow comparison links in both directions.
- Confirm that figures agree with the recorded results.
- For a chapter walkthrough, use **Inspect replay** and **Return to story** at both the cause and consequence.
- Confirm that returning restores the originating chapter.

For working examples, see [Rent](../../../../spec/tabacus_tools/viewer/examples/rent.py)
for authored focuses, [Settlement](../../../../spec/tabacus_tools/viewer/examples/settlement.py)
for guided comparison and [Utilities](../../../../spec/tabacus_tools/viewer/examples/expenses.py)
for a correction affecting two bills. Run from `spec/` with a fresh absolute output path.

```console
python -B -m tabacus_tools.viewer.examples.rent "/absolute/path/to/rent.html"
```
