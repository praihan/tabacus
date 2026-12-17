# Pass C — Simplify the Casebook viewer

**Proposed work.** Start with C1–C3 so the replay, chapters and receipts can
agree on a recorded moment. C4 and C5 simplify how the browser navigates and
describes that evidence.

A reader who chooses **Inspect replay** should land on the exact attempt,
Circle and member the chapter describes. **Return to story** should take them
back to the originating chapter, even after they explore another case.

## Why change it?

The [replay focus](../tabacus_tools/viewer/_render.py) uses `group_key`,
`event` and a numeric `member_id`. A [chapter](../tabacus_tools/viewer/_chapters.py)
uses `group`, `position` and a member with a string ID. Bookmarks use a
third variation. Each consumer has to reconcile those differences.

In a synthetic payment from Jo to Maya, their IDs were `9007199254740992`
and `9007199254740993`. JavaScript rounded Maya's numeric ID to Jo's. The
chapter selected Maya, the replay selected Jo, and Maya's breakdown showed
$0 received for a $1 payment.

## Target architecture

```mermaid
flowchart TD
    accTitle: How a recorded run becomes a walkthrough
    accDescr: Python resolves destinations and serializes recorded facts. The browser uses one timeline and navigation policy for chapters and replay.

    run[Casebook RunResult]
    subgraph python["Python · prepare the walkthrough"]
        cases["_cases.py · resolve destinations"]
        chapters["_chapters.py · prepare chapters and receipts"]
        facts["_serialize.py · capture recorded facts"]
        render["_render.py · assemble HTML and JSON"]
        cases -->|Review focus| render
        cases -->|Supporting moments| chapters
        chapters --> render
        facts --> render
    end
    run --> cases
    run --> facts

    subgraph browser["Browser · explore the evidence"]
        timeline["timeline.js · Circle history"]
        nav["navigation.js · choose a moment"]
        replay["viewer.js · replay"]
        reader["chapters.js · narrative"]
        format["format.js · shared labels"]
        timeline --> nav
        nav --> replay
        nav --> reader
        format --> replay
        format --> reader
    end
    render -->|Recorded steps and snapshots| timeline
    render -->|Destinations| nav
```

Keep the [public Python API](../tabacus_tools/viewer/__init__.py) intact.
Continue to pass recorded evidence positionally and presentation options by
keyword. Use [`RunResult.recorded_step()`](../casebook/results.py) for the
original expense or payment and `run.attempts` for corrections and trials.

## Implementation order

### C1 — Test Python output against the actual JavaScript

Extend the [Python viewer tests](../tests/tabacus_tools/test_viewer.py) and
reuse the [Node test harness](../tabacus_tools/viewer/tests/viewer.test.cjs).
Render small, dedicated Casebook stories in Python and pass the embedded JSON
to Node through stdin. Load the same scripts as the walkthrough. Keep the
tests independent of removable research findings.

Exercise every action and check kind, including missing values, zeroes,
failures and expected rejections. Check authored and temporary focuses,
multiple Circles, repeated local story IDs, chapter links and receipts.
Establish the passing baseline first. Add the large-ID regression with C3.

### C2 — Separate case declarations from HTML assembly

Move `Case`, `Focus`, `Interpretation` and position lookup into `_cases.py`.
Let `_chapters.py` import from it directly, removing the import back into
`_render.py`. Keep case selection, deterministic case IDs, `render()`,
`render_finding()` and HTML assembly in `_render.py`.

Re-export the same names from `viewer`. Verify that this move alone leaves
the embedded evidence unchanged for plain, narrated and failed runs.

### C3 — Resolve each destination the same way

Use one internal destination shape for a review focus, a chapter's `at`
and a receipt's `reference`. A bookmark can add navigation settings and
represent a whole-Circle selection.

```json
{
  "story": "rent",
  "group": "home",
  "circle": "Home",
  "position": 2,
  "member": { "id": "1", "name": "Jo" }
}
```

- Resolve the exact run and attempt by identity. Emit the walkthrough's
  deterministic case ID in `story`. Look up the member in the recorded Circle.
- Count attempts within that Circle, including setup and rejected trials.
  Position zero is the opening ledger. Checks attach to the current position.
  Keep Casebook step numbers and snapshot indices distinct from positions.
- Serialize every member ID as a string, including IDs nested in actions,
  checks, payments and suggestions. Keep Python IDs and integer cents unchanged.
- Keep `interpretation` and `compare_to` alongside the focus destination.
  A supporting chapter may select another member without changing the
  authored focus. A receipt still requires the same Circle and an expense
  present at both events.

Migrate Python and JavaScript together. Verify that the large-ID example
selects Maya in both views and reports exactly $1 received.

### C4 — Separate navigation from interface updates

Move replay selection, case switching, bookmark creation and restoration,
chapter lookup and corresponding-position logic into `navigation.js`.
Rename the remaining JavaScript `guide` references to `focus`. Keep DOM updates
and event handlers in `viewer.js` and `chapters.js`. Register new scripts in
[`scripts.json`](../tabacus_tools/viewer/assets/scripts.json).

| Navigation request | Required behavior |
| --- | --- |
| Open an authored chapter or receipt | Require the exact destination. If it cannot be resolved, show the replay with an explanation. |
| Restore a stale bookmark | Recover a valid selection without carrying a member into the wrong Circle. |
| Inspect and return | Preserve the originating chapter separately from the replay cursor. |
| Open a failed story | Show the failure directly, including failures during setup. |

### C5 — Share factual labels across views

Move money, date, time, identifier, split and contribution formatting into
`format.js`. Keep contextual explanations in the views that use them.

For a $40 shelf with Maya listed at $40 and Jo at $0, the current event
title says “Maya and Jo paid $40 for Shelf.” Show “Shelf cost $40” with
“Maya contributed $40 · Jo contributed $0.” Preserve the zero entry and
leave the product question of who counts as a payer open.

## Verification and scope

Run the focused Python and Node tests after each pass. Finish with
[`just check`](../README.md#development). Inspect a narrated comparison in
the browser, follow both comparison links, restore a saved selection and
return to the original chapter. Confirm that Casebook commentary and AI
interpretations remain visibly distinct.

Keep the existing snapshot indexing, browser timeline construction and CSS.
The viewer consumes recorded results without rerunning stories or calculating
settlements. No product rules or accepted expectations change in this pass.
