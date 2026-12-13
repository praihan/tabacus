---
name: tabacus-visualize
description: Show a read-only Tabacus Casebook replay in the shared group viewer. Use for a numbered finding, an accepted scenario ID, member perspectives, payment history or comparisons between variations, alone or during tabacus-review.
---

# Visualize a Tabacus story

Use the shared viewer to show what happened, who was affected and how the
outcome changes across cases. The checkout root is three directories above
this skill. Keep the viewer read-only. Selections are never decisions.

## Choose what to show

Read the [numbered finding](../../../spec/exploration/findings/), relevant
[scenarios](../../../spec/scenarios/), fixtures, prior notes and
[written rules](../../../spec/tabacus-rules-of-engagement.md). When invoked
during a review, use the product question and contrasts from
[the reviewer](../tabacus-review/SKILL.md).

Identify the consequential event and the member whose experience makes
it easiest to see. Prefer an ordinary household example. A cent of rounding
rarely warrants attention. A cent that redirects a large payment might.

Use the host **Visualize** skill when available. Read its current guidance.
Choose a fresh absolute output path in the thread's writable visualization
directory, outside Git. **Always use wide mode** (`"mode":"wide"`) for
this viewer. In a terminal without inline rendering, give a short
before/after comparison in conversation.

## Build from executed evidence

Run from `spec/` with its Python (`.venv/Scripts/python.exe` on Windows,
`.venv/bin/python` on POSIX, or `uv run --locked python`).

Read [the walkthrough recipe](references/viewer.md). Import `catalog` and
`viewer` from [tabacus_tools](../../../spec/tabacus_tools/README.md).
Reuse any `RunResult` values from the review. Otherwise, run the declarations
once with `catalog.run_finding(1)` for a numbered finding of any priority
or status, or `catalog.run_scenarios(*ids)` for accepted stories in menu order.

Pass those results straight to `viewer.render(runs)`. For a numbered item,
supply its identifier as `source="001"`. Keep any temporary driver outside
the repo. For an ordinary replay, omit the guidance. For a finding or an
interesting contrast, follow the
[rent example](../../../spec/tabacus_tools/viewer/examples/rent.py).
Supply a short shared title and distinct **Case** labels in replay order.
Use `viewer.Focus` to align the corresponding event and member across cases.
Include setup actions and rejected attempts in the event count.
Event zero is the founding ledger.

Check each result's `passed` flag. Preserve failed runs and point out the
failed step, expected result and observation. A rejected edit or failed
trial never changes the ledger. If assembly fails, report the error and
discard stale output.

## Explain only what needs explaining

Keep **What changed?** visible. It compares the recorded snapshots. The
timeline shows execution order, including setup. **Details** opens a receipt
without moving the cursor. **View as** changes the member panel independently.
**Group** shows the entire Circle. The **Debug toolbox** starts collapsed
and translates checks at the selected event into ordinary language.

Use an optional **AI interpretation** only when the consequence is genuinely
surprising or the product question needs explanation. Write a short question,
a plain-language explanation and a concrete takeaway. Distinguish a plausible
expectation from the written design and the actual outcome. The viewer adds
supporting figures from Casebook. Link to a contrasting case if it helps.
Skip the note on routine steps and controls.

Verify the opening view and comparison against the executed steps. Distinguish
when money changed hands from when someone recorded it. Never infer which
suggestion a person saw. Point the reader to one useful event or contrast
without repeating the screen.

Keep the shared layout, controls, styling and semantic checks. Never add
settlement or allocation logic in JavaScript. Never load code from a view,
call a server, commit generated HTML, or edit research records during a
walkthrough. For edits or new experiments return to the reviewer.
