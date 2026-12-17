---
name: tabacus-visualize
description: Show a read-only Tabacus Casebook replay in the shared group viewer. Use for a named finding, an accepted scenario ID, member perspectives, payment history or comparisons between variations, alone or during tabacus-review.
---

# Visualize a Tabacus story

Use the shared viewer to show what happened, who was affected and how the
outcome changes across cases. The checkout root is three directories above
this skill. Keep the viewer read-only. Selections are never decisions.

## Choose what to show

Read the [finding](../../../spec/exploration/findings/), relevant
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

Read [the walkthrough recipe](references/viewer.md). Import `replay`,
`research` and `viewer` from [tabacus_tools](../../../spec/tabacus_tools/README.md).
Reuse the reviewer's verification for each finding. Otherwise call
`checked = research.finding(name).verify()` or
`checked = research.read_finding(folder).verify()`. If `checked.blockers`
is nonempty, omit that finding and include any reported story and step
in the explanation. Use retained runs only for diagnosis in that case.
If verification itself crashes, report the incomplete check and skip
the affected walkthrough.

- **One finding** — Inspect `checked.for_review()`. For reproducible
  failures use `viewer.render_finding(checked)`. Otherwise write one
  `viewer.Interpretation` per marked moment. Call
  `viewer.render_finding(checked, example=example, control=control)`.
  Omit `control` when absent. The viewer supplies labels and both links.
- **Accepted stories** — Reuse recorded runs or call
  `replay.run_scenarios(*ids)`. Use `viewer.render(*runs)` for unmarked
  stories. For each marked story, pass a `viewer.Case` with its
  interpretation. To guide an unmarked story, add
  `focus=viewer.Focus(step=attempt, member=member)` from that run.
- **Custom comparisons** — Take the runs from each `checked.for_review()`
  or accepted scenario. Pass cases in menu order to `viewer.render`.
  Give each a distinct label and use the actual target run for
  `compare_to`. The viewer handles shared story IDs. See the
  [rent example](../../../spec/tabacus_tools/viewer/examples/rent.py).

Keep temporary drivers outside the repo. Use a short shared title.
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

The author's **Casebook** commentary explains individual attempts. Check it
against the observed changes. Keep it separate from the conversational
interpretation and avoid repeating it.

Every **Review focus** must have a collapsible **AI interpretation**.
Write a short question, explain the observed result using the relevant
rule and give a practical takeaway. Distinguish likely expectations from
what the replay shows. For a control, briefly explain which change led
to the different outcome. Leave ordinary steps factual. The viewer adds
the supporting figures from Casebook.

Open each marked event and verify that its interpretation expands.
Follow comparison links and check that they open the intended events.
Verify the opening view and comparison against the executed steps. Distinguish
when money changed hands from when someone recorded it. For a
[payment count or total](../../../spec/casebook/README.md#counting-recorded-payments),
identify the sender or recipient and any starting payment used by the
check. Keep outstanding suggestions separate. Never infer which
suggestion a person saw. Point the reader to one useful event or contrast
without repeating the screen.

Keep the shared layout, controls, styling and semantic checks. Never add
settlement or allocation logic in JavaScript. Never load code from a view,
call a server, commit generated HTML, or edit research records during a
walkthrough. For edits or new experiments return to the reviewer.
