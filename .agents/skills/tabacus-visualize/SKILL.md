---
name: tabacus-visualize
description: Show a read-only Tabacus Casebook replay in the shared group viewer. Use for a numbered finding, an accepted scenario ID, member perspectives, payment history or comparisons between variations, alone or during tabacus-review.
---

# Visualize a Tabacus story

Use the shared viewer to show what happened, who was affected and how the
outcome changes across cases. The checkout root is three directories above
this skill. Keep the viewer read-only. Selections are never decisions.

## Choose what to show

Read the [finding or coverage candidate](../../../spec/exploration/), relevant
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

- **For a finding or an interesting contrast**, read
  [the walkthrough recipe](references/viewer.md) and follow the
  [rent example](examples/rent.py). Use a temporary Python driver outside
  the repo. Run the selected declarations once, or reuse the reviewer's
  existing results. Supply a short shared title and a distinct **Case**
  label naming the changed fact for each story. Use `Focus` to align the
  corresponding event and member across cases. Include setup actions and
  rejected attempts in the event count. Event zero is the founding ledger.
- **For an ordinary replay**, the existing exporter can generate a factual
  view without guidance. A number selects every variation, including
  closed items. An exact accepted ID selects a single story. Omit
  `--viewer` for JSON on stdout. Optional `--label` arguments follow
  declaration order.

```sh
python -B -m exploration.visuals 001 --viewer "/absolute/output/cabin.html"
python -B -m exploration.visuals splits.correct_settled_rent --viewer "/absolute/output/rent.html"
```

Check verdicts before presenting the result. The exporter preserves failed
runs and exits nonzero. Point out the failed step, expected result and
observation. A rejected edit or failed trial never changes the ledger. If
assembly fails, report the error and discard stale output.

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
