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
    accTitle: From stories to research outputs
    accDescr: The catalog runs research examples and accepted scenarios. The viewer and report share the same recorded evidence. The session saves the finished digest.

    research["research<br/>Findings"] --> catalog["catalog<br/>Run Casebook stories"]
    cases["Accepted<br/>scenarios"] --> catalog
    catalog -->|RunResult| evidence["evidence<br/>Select recorded events"]
    evidence --> report["report<br/>Summarize"]
    evidence --> viewer["viewer<br/>Render replay"]
    report --> session["session<br/>Save the digest"]
```

| Module | Responsibility |
| --- | --- |
| [`research`](research.py) | Read and validate research records |
| [`catalog`](catalog.py) | Discover and execute stories, verify results |
| [`session`](session.py) | Coordinate exploration attempts, deadlines and checkpoints |
| [`evidence`](evidence.py) | Select and capture relevant recorded events |
| [`report`](report.py) | Produce a human-readable digest and structured data |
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

The saved finding identifies the particular events that best demonstrate
its consequence.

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

## Exploration sessions

A session coordinates one investigation and keeps a local record of its
progress.

```text
exploration/runs/<session>/
    session.json
    digest.json
```

`session.json` records the topic, deadline, attempts and pending work.

`digest.json` contains the verified results of a completed session.

New findings are prepared outside the public research inbox. Completing
an attempt publishes the corresponding finding. Existing evidence can
also be extended.

Closing the session verifies the evidence and produces its digest.
Reopening a finished session returns the original digest.

See the [checkpoint recipe](../../.agents/skills/tabacus-explore/references/run.md)
for the session API and recovery procedure.

## Reporting

To preview a digest, choose an item to reproduce and report.

```python
from tabacus_tools import catalog, report, research

items = research.read_index().inbox()
if items:
    checked = catalog.verify([items[0].number])
    digest = report.build(checked)
    print(report.text(digest))
```

The structured digest contains verification results, changed findings,
supporting evidence and relevant limitations.

The human-readable digest presents up to three highlights and a
recommended next step.

The reporting limit does not restrict how many findings an investigation
can produce.

## Visualization

The viewer consumes executed Casebook results.

```python
from tabacus_tools import catalog, viewer

runs = catalog.run_scenarios("payments.partial_rent")
fragment = viewer.render(runs)
```

A guided research replay additionally identifies the review focus and
supplies a collapsible AI interpretation for each marked event, including
controls.

The viewer and digest use the same evidence-selection helpers so a
reported consequence can be inspected in its original context.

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
