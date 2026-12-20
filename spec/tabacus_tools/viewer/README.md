# Tabacus viewer

The viewer turns recorded [Casebook results](../../casebook/results.py) into
one offline HTML fragment. Readers can follow a guided story, inspect the
event behind a chapter and return to that chapter, or open a replay directly.

Start with the [public API](__init__.py). Pass original runs or labeled
[`Case` objects](_presentation.py) to `render()`. For a verified finding,
`render_finding()` selects the runs through [`for_review()`](../research.py)
and calls the same renderer. Blocked findings cannot be presented.
Reproducible failures open at the failed expectation without guidance.

See [Rent](examples/rent.py) for comparing cases, [Settlement](examples/settlement.py)
for a guided story and the [authoring guide](../../../.agents/skills/tabacus-explain/references/viewer.md)
for choosing focuses, captions and illustrations.

## Architecture

**Python establishes what happened. Codex decides what's interesting about
it. The viewer displays both consistently.**

```mermaid
flowchart TD
    accTitle: One walkthrough from the same recorded runs
    accDescr: The story and the replay use the same exact attempts. Only the story needs chapters. Inspect opens the replay at a chapter's destination.
    runs[Casebook results] --> timeline[Timeline per run]
    skill[Explain skill] --> chapters[Ordered chapters]
    timeline --> reader[Reader and illustrations]
    chapters --> reader
    timeline --> replay[Replay and account changes]
    reader --> document[One offline fragment]
    replay --> document
    document --> story[Story]
    document --> inspect[Direct replay]
    story -->|Inspect replay| inspect
    inspect -->|Return to story| story
```

Keep the original `RunResult` objects. Each Circle starts at event zero.
Every attempt adds an event, including a rejected edit. Checks add no events.
Casebook stops at the first failure, so only the final step can need a
[failure report](../../casebook/reporting/text.py). It appears at that
Circle's last event, which can be event zero. Passing checks stay in Casebook.
Python resolves each chapter to an exact run, Circle, attempt and member.

## Where a change belongs

| Concern | Start here |
| --- | --- |
| Financial rules and balances | [Tabacus rules](../../tabacus_rules/__init__.py) |
| Actions, snapshots, commentary and checks | [Casebook](../../casebook/results.py) |
| Narrative choices and interpretation | [Explain](../../../.agents/skills/tabacus-explain/SKILL.md) |
| Attempts and chapter destinations | [Timeline](_timeline.py) and [chapters](_chapters.py) |
| Account changes and suggested payments | [Comparisons](_changes.py) and [summary](components/summary.py) |
| Replay and illustrations | [Components](components/) and [assembly](_render.py) |
| Selections and interactions | [Controller](assets/viewer.js) |
| Presenting the selected account | [Evidence](assets/evidence.js) |
| Layout, theme and narrow screens | [Replay CSS](assets/viewer.css) and [chapter CSS](assets/chapters.css) |

## Story and replay

**Inspect replay** opens the standard replay at the chapter's destination.
Narration and captions stay in the story. Replay shows recorded events,
Casebook commentary and any labeled AI note at the review focus.
In [Settlement](examples/settlement.py), the payment chapter and assessment
inspect the same event. **Return to story** resumes the original chapter
even after switching members or cases.

Selecting a case or Circle opens its focus, failure or final event.
**Compare** opens the target case at its own destination and keeps the
member perspective when the Circle and member match. Reloading starts over.
When available, Codex receives the current selection via `modelContent`.
Reports of 16 KiB or more are skipped. Navigation works offline.

## Testing

This internal tool prioritizes faithful evidence and reliable primary workflows.
Use focused Python tests for evidence preparation and a few [browser tests](tests/browser.py)
for representative walkthroughs. Leave minor presentation details to manual review.

Run [the development checks](../../README.md#development) and `just viewer-browser`.
From `spec/`, `python -m tests.tabacus_tools.viewer_samples` measures complete
fragments. Rendering fails above 1,000,000 UTF-8 bytes to avoid truncating evidence.
