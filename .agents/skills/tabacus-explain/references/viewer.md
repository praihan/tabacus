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

For a passing story, build chapters from the original `selection.example`
and `selection.control` (when present) and pass `narrative=story` to
`viewer.render_finding(checked, ...)`. The viewer labels and links a pair
both ways. A direct replay can include optional plain text in `example_note`
or `control_note` at each marked focus. Omit `control_note` for a single run.

## Show accepted scenarios

Use the [settlement scenarios](../../../../spec/scenarios/settlement/test_plans.py)
to compare Ana's suggested recipient after Bo pays Cy $10 or $9.

```python
from casebook import expense, payment
from scenarios.settlement.test_plans import ana
from tabacus_tools import replay, viewer

half, part = replay.run_scenarios(
    "settlement.half_payment_changes_both_recipients",
    "settlement.below_half_keeps_recipients",
)
```

If a run fails, pass the failed runs directly to `viewer.render(*failed)`
and stop there. On success, `viewer.render(half, part)` gives a factual
replay. Each run opens at its marked focus or at the ending in group view.

## Compare cases

Choose a member and original attempt with `Focus` for unmarked runs.
For marked runs, omit `Case.at` to respect the author's focus. Use
`recorded_step()` for original entries, including setup. Specify `group=`
when Circles share a record ID. For corrections and trials, select the exact
attempt from `run.attempts`. Pass each run once, with a distinct label.
`compare_to` targets the original run, even if story IDs repeat.

```python
cases = (
    viewer.Case(
        half, label="Bo pays $10", compare_to=part,
        at=viewer.Focus(half.recorded_step(payment("half")), member=ana),
    ),
    viewer.Case(
        part, label="Bo pays $9", compare_to=half,
        at=viewer.Focus(part.recorded_step(payment("part")), member=ana),
    ),
)
title = "Who gets Ana's $10?"
```

For direct replay call `viewer.render(*cases, title=title)`. An optional
`Case.note` is a plain-text AI note about the focused member and event.
Keep raw replays free of notes. For a story write the explanation once
in the chapter instead.

## Open a story on chapters

Use one ordered sequence. A chapter follows the case's focus by default.
Override `at` for a supporting event without moving the review focus.

```python
story = viewer.Narrative(
    chapters=(
        viewer.Chapter(
            half, label="Two bills", title="Ana owes $10 for coffee",
            at=viewer.Focus(half.recorded_step(expense("lunch")), member=ana),
            narration="Dev paid for Ana's coffee. Cy covered Bo's $20 lunch.",
            visual="plan",
        ),
        viewer.Chapter(
            half, label="Bo pays", title="Ana’s suggested recipient changes",
            narration="Bo pays Cy half his lunch bill. Ana still owes $10, "
                      "but Tabacus now suggests she pay Cy instead of Dev.",
            caption="Both pairings take two transfers. Ana comes first by sender ID, "
                    "and Cy has the lower recipient ID.",
            caption_label="Why Cy?", visual="plan-change",
        ),
        viewer.Chapter(
            part, kind="comparison", title="What if Bo pays Cy $9 instead?",
            narration="Bo still owes $11. Ana's suggested recipient stays Dev.",
            visual="plan",
        ),
        viewer.Chapter(
            half, kind="assessment", title="Ana's balance alone hides the change",
            narration="Ana would need to check the recipient again to follow the new suggestion.",
            caption="The story doesn't establish whether Ana saw or acted on either suggestion.",
            visual="plan-change",
        ),
    ),
)
fragment = viewer.render(*cases, title=title, narrative=story)
```

**Inspect replay** reuses the chapter's title and narration. A caption
becomes an expandable note. Use `caption_label` for a specific question.
The evidence follows the selected member while the explanation identifies
the chapter's subject. When several chapters share an event, the originating
chapter takes precedence. At other events the first matching chapter in
story order supplies the explanation. Unannotated events use factual titles.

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
Use only the supplied viewer assets. Never execute code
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
- Check each caption or note against its subject and recorded event.
- Follow comparison links in both directions.
- Confirm that figures agree with the recorded results.
- For a chapter walkthrough, use **Inspect replay** and **Return to story** at both the cause and consequence.
- Switch members. Verify that evidence follows the selection while the
  explanation stays with its subject. Return to the originating chapter.

The viewer always opens at its intended starting point. Treat any
`modelContent` selection reported to Codex as a hint for follow-ups.
Check the run, Circle, event and member against the evidence.

For working examples, see [Rent](../../../../spec/tabacus_tools/viewer/examples/rent.py)
for authored focuses, [Settlement](../../../../spec/tabacus_tools/viewer/examples/settlement.py)
for guided comparison and [Utilities](../../../../spec/tabacus_tools/viewer/examples/expenses.py)
for a correction affecting two bills. Run from `spec/` with a fresh absolute output path.

```console
python -B -m tabacus_tools.viewer.examples.rent "/absolute/path/to/rent.html"
```
