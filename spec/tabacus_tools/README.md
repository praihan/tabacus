# Tabacus tools

These developer tools run from `spec/` in the [spec environment](../README.md).
They live outside the installable rules package. Skills choose the question,
the evidence and the explanation. The Python modules handle the parts that
should be reproducible across reviews.

## Inspect and show the same evidence

```python
from tabacus_tools import catalog, research, viewer

runs = catalog.run_scenarios(
    "splits.correct_settled_rent",
    "splits.correction_stops_at_next_definition",
)
for result in runs:
    if not result.passed:
        failed = result.steps[-1]
        print(failed.location, failed.step, failed.observation)

fragment = viewer.render(runs, title="Correcting September rent")
```

- For a numbered finding, use `runs = catalog.run_finding(1)`
  and `viewer.render(runs, source="001")`. The optional source labels the
  walkthrough and scopes saved selections. Omit it to use the story IDs.
  A lookup checks the numbers and metadata of all findings, including
  closed ones. Only the selected finding's `cases.py` is executed.
- To list open routine findings without running them, use
  `research.case_files(open_only=True, priority="routine")`. An omitted
  priority in a finding means `"normal"`. `catalog.run_open()` runs
  open findings of both priorities.
- Read `result.steps` in execution order, including fixture setup. For each
  step, compare `before` and `after` to see what changed. A failed expectation
  returns a result ending on that step. A missing or ambiguous selection
  raises an error before any selected scenario runs.
- If you already have a [Casebook](../casebook/README.md) declaration,
  pass it to `casebook.execution.run` and give `viewer.render` a sequence
  of the resulting [RunResult](../casebook/results.py) objects. Rendering
  never discovers or reruns a scenario.
- To align a walkthrough to a specific event and member, supply a
  `viewer.Focus` for each relevant story ID. See the
  [rent example](viewer/examples/rent.py) and
  [guided walkthrough](../../.agents/skills/tabacus-visualize/references/viewer.md)
  for labels, links and optional `viewer.Interpretation` notes.

## Where changes belong

Keep [research records](../exploration/README.md), candidate cases and
experiments in `exploration/`. Only the catalog loads candidate Python files.
Use it with trusted declarations. Importing `research` alone is sufficient
to check metadata. The viewer depends on Casebook results and its own assets,
so it also works without any research records or Codex session.

| Responsibility | Source |
| --- | --- |
| Index findings with `case_files()`, check metadata and decision links with `validate_records()` | [research.py](research.py) |
| Execute a finding, all open findings (`run_open()`) or selected accepted stories | [catalog.py](catalog.py) |
| Convert results into local snapshot indices and tagged records | [_capture.py](viewer/_capture.py) |
| Validate guidance, capture the runs and assemble the HTML fragment | [_render.py](viewer/_render.py) |
| Set the script order shared by the renderer and the Node tests | [scripts.json](viewer/assets/scripts.json) |
| Define semantic regions, native controls and scoped light/dark layouts | [viewer.html](viewer/assets/viewer.html) and [viewer.css](viewer/assets/viewer.css) |
| Validate snapshot continuity and preserve execution order | [timeline.js](viewer/assets/timeline.js) |
| Choose a member and describe balance, share and payment changes | [changes.js](viewer/assets/changes.js) |
| Render the comparison and optional interpretation | [summary.js](viewer/assets/summary.js) |
| Build historical receipts independently of the current selection | [history.js](viewer/assets/history.js) |
| Render expenses, payments, named splits and members | [views.js](viewer/assets/views.js) |
| Explain assertions, failures and rejected attempts | [checks.js](viewer/assets/checks.js) |
| Own selection, navigation, disclosure and host bookmarks | [viewer.js](viewer/assets/viewer.js) |

## Invariants worth preserving

- Each Circle has its own starting snapshot. Keep steps in runner order,
  including equal timestamps. Every step starts where the previous local
  one ended. The final local index must match Casebook’s final snapshot.
- The runner’s `after` index determines the committed ledger. A trial under
  `rejects` can observe acceptance and still leave the ledger untouched.
  Keep names from attempted edits separate from founding membership.
- Amounts are integer cents. Charts display recorded shares or relative
  weights. Rounded percentages never drive financial calculations. Show all
  suggested transfers, including multiple payments for one sender.
- Preserve calendar days and UTC instants separately. A payment’s recorder
  can be someone other than its sender. An earlier receipt must keep the
  allocation seen at that event.
- Only checked-in scripts execute. Story text, identifiers and AI notes
  travel as compact JSON in an escaped, inert template. This leaves more
  room for snapshots within the host's 1 MB limit. Use DOM text nodes to
  display those values.
- The host bookmark contains only selections. Validate it against the
  current run and never write it back while restoring.
- When extending Casebook, add the corresponding action receipt and label or
  semantic check formatter. Preserve expected and observed values on failure.
  Keep case-specific presentation in the driver.

## Verify changes

Run the [spec checks](../README.md#run-from-this-directory) from `spec/`.
For a focused pass use `python -B -m pytest tests/test_tabacus_tools.py`
and `node --test tabacus_tools/viewer/tests/viewer.test.cjs`. The latter
requires Node 20 or newer and no npm packages.

Preview the rent example and finding 002 in wide mode. Check a narrow screen,
keyboard navigation, both themes, and the initially closed debug toolbox.
In 001 inspect the cabin receipt before and after the correction. Confirm
the earlier receipt retains its original shares. Use
`groups.same_expense_id_in_two_circles` to verify the independent ledgers.
