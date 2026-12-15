# Tabacus research tools

`tabacus_tools` is the Python infrastructure behind exploration, review
and visualization.

It manages research records, executes Casebook stories, verifies evidence
and presents the results.

For instructions on using the skills, see the
[operator handbook](../exploration/README.md).

## Architecture

```mermaid
flowchart TD
    accTitle: How research reaches review
    accDescr: The catalog replays a draft twice before publication. Review uses the saved finding and fresh replays of its stories.

    draft[Draft] -->|Verify twice| catalog[Casebook catalog]
    catalog -->|Reproducible| findings[Findings]
    findings -->|Read and compare| review[Review]
    findings -->|Replay| catalog
    cases[Accepted scenarios] --> catalog
    catalog -->|RunResult| evidence[Recorded evidence]
    evidence --> viewer[Interactive replay]
    viewer --> review
```

| Module | Responsibility |
| --- | --- |
| [`research`](research.py) | Read, draft and publish findings |
| [`catalog`](catalog.py) | Discover and replay stories, verify evidence |
| [`evidence`](evidence.py) | Select marked stories, inspect snapshots and capture replays |
| [`viewer`](viewer/) | Present interactive replays |

The financial rules live in `tabacus_rules`. Casebook executes them.
The research tools work with the resulting evidence.

## Discovering research

Run the following examples from `spec/` using its Python environment.

```python
from tabacus_tools import research

index = research.read_index()
print(index.brief())
```

The index reads and validates [finding metadata](../exploration/records.md)
without executing the accompanying stories.

For review, ask the index for a summary of the evidence.

```python
print(index.review_brief())
```

This includes each finding's principal consequence, giving the reviewer
enough context to identify related evidence.

The reviewer synthesizes product questions during the conversation.

## Replaying stories

### An accepted scenario

```python
from tabacus_tools import catalog

runs = catalog.run_scenarios("payments.partial_rent")

for result in runs:
    print(result.story_id, result.passed)
```

### An exploration finding

```python
from tabacus_tools import catalog, research

items = research.read_index().inbox()

if items:
    runs = catalog.run_finding(items[0])
```

A finding can contain several stories, including an example, a comparison
and additional variations.

The finding names the example and control by story ID. Each selected story
marks its decisive attempt with [`.focus_on(member)`](../casebook/README.md#focus-and-notes).
Inspect `result.focus` for the member, commentary and before/after snapshots.
Verification reports a missing focus on a passing selection.

Only execute trusted local declarations. Loading a `cases.py` file executes
Python code.

## Verifying evidence

```python
from tabacus_tools import catalog

checked = catalog.verify()

for issue in checked.issues:
    print(issue.number, issue.kind, issue.message)
```

Verification replays changed findings twice and compares the ordered
results. It also checks the remaining inbox once by default.

To verify just one finding, supply its number and set `include_open=False`.
This example uses the first item in the inbox.

```python
from tabacus_tools import catalog, research

items = research.read_index().inbox()
if items:
    checked = catalog.verify([items[0].number], include_open=False)
    print(checked.issues)
```

Verification helps distinguish several different problems.

| Problem | Meaning |
| --- | --- |
| Failed expectation | The recorded outcome differs from the declared expectation |
| Unstable replay | Repeated executions produced different evidence |
| Invalid evidence | The declaration or selected event cannot support the finding |

Preserve failing expectations and their observed results. A failure may
be the most important outcome of an investigation.

## Publishing a finding

Work from `spec/` with one writer per checkout. Create a draft for a new
consequence or copy an existing finding by number.

```python
from tabacus_tools import research

folder = research.draft("overpayment")  # Or research.draft(8) to extend 008
print(folder)
```

Edit [the research files](../exploration/records.md) in that directory.
If you start a new Python process, use `Path` with the printed path.
Calling `draft` again creates a separate copy.

```python
checked = research.publish(folder)
for number, runs in checked.runs.items():
    print(checked.index.finding(number).summary(), len(runs))
for issue in checked.issues:
    print(issue.kind, issue.message)
```

Publication checks story IDs across the inbox and replays the draft twice.
A malformed or unstable draft stays in scratch for correction. A reproducible
failure is published with its expectation intact. Read `checked.issues`
before describing the outcome.

New numbers become permanent at publication. If someone changed or retired
the original while you worked, compare with the latest inbox before
transferring any useful changes into a fresh draft.

If a process dies during a folder swap, the index flags the `.previous`
backup. Restore its original name if the live folder is missing. If both
exist, compare them and verify the live stories before removing the backup.

## Inspecting the evidence

```python
from tabacus_tools import catalog, evidence, research

item = research.read_index().finding(8)
for result in evidence.select(item, catalog.run_finding(item)):
    print(result.story_id, result.passed)
    step = result.focus
    if step and step.focus_member:
        member = step.focus_member
        print(member.name, step.after.balances[member].cents, step.commentary)
```

`evidence.at_focus` returns each Circle's snapshot at the marked action.
Later payments only appear in later snapshots. Use `evidence.capture(result)`
for a JSON-compatible replay, including commentary and failed checks.

The explorer summarizes discoveries in chat. Review reads the current
findings and can replay them whenever the rules change.

## Visualization

The viewer consumes executed Casebook results.

```python
from tabacus_tools import catalog, viewer

runs = catalog.run_scenarios("payments.partial_rent")
fragment = viewer.render(runs)
```

For a marked scenario, pass `interpretations={story_id: note}` to
`viewer.render`. For a finding, use `viewer.render_finding(item, runs,
interpretations=notes)`. Each focus, including the control, needs a
collapsible AI interpretation. Casebook commentary stays with its action
and can appear at other steps without adding a review focus.

The viewer uses the same marked stories and recorded steps as verification.

See the [walkthrough recipe](../../.agents/skills/tabacus-visualize/references/viewer.md)
for guided comparisons and the [rent example](viewer/examples/rent.py)
for a complete presentation.

## Important conventions

- Store monetary values in integer cents.
- Check `amount.cents == 0` explicitly. A zero-valued `Money` object is truthy.
- Preserve the distinction between payment dates and recording instants.
- Count attempted actions locally within each Circle, including setup and rejected attempts.
- An expectation checks a snapshot without creating a new event.
- Preserve failed evidence and distinguish an attempted action from a committed ledger change.
- Render recorded results directly. Keep financial calculations out of the viewer.

## Development checks

Run the [specification checks](../README.md#run-from-this-directory) and
the viewer's JavaScript tests.

```console
node --test tabacus_tools/viewer/tests/viewer.test.cjs
```

The viewer tests require Node 20 or later and use its built-in test runner.

Pytest checks the research record structure. Execute research stories
explicitly through `catalog.verify()` to verify their behavior.
