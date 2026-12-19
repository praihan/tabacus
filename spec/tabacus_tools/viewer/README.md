# Tabacus viewer

The viewer turns recorded [Casebook results](../../casebook/results.py) into
one offline HTML fragment. Readers can explore the replay directly or follow
a story, inspect the event behind a chapter and return to that chapter.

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
| Selections and interactions | [Navigation](assets/navigation.js) and [controller](assets/viewer.js) |
| Presenting the selected account | [Evidence](assets/evidence.js) |
| Layout, theme and narrow screens | [Replay CSS](assets/viewer.css) and [chapter CSS](assets/chapters.css) |

## Inspecting a chapter

In [Settlement](examples/settlement.py), the payment chapter and assessment
inspect the same event. The browser uses the originating chapter's title,
narration and optional caption there. At other events it uses the first
matching chapter, if any. Switching from Ana to Cy keeps Ana's story in
place while the evidence and personal ledger follow Cy. Casebook comments
remain separate from AI narration and optional direct replay notes.

In [Utilities](examples/expenses.py), a split correction at event 6 changes
Jo's electricity share from $30 to $45 and internet from $20 to $30.
Python marks changed shares, balances and suggestions. The header and
evidence reuse the [account versions](components/members.py) already
in the [ledger](components/ledger.py). Each [receipt](components/history.py)
retains its original figures. Only bundled assets supply code.

## What to protect

- Navigation lives in the open viewer. Reloading opens the first chapter,
  the focused event or the ending in group view. Failures open at the discrepancy.
- After a selection, report the current perspective and the narration's
  subject to Codex via `modelContent` when available. Skip reports of 16 KiB
  or more. Navigation works offline and never reads saved state.
- Run [the development checks](../../README.md#development) including
  `just viewer-browser`. From `spec/`, `python -m tests.tabacus_tools.viewer_samples`
  measures complete fragments. A replay over 1,000,000 UTF-8 bytes raises an
  error. Never truncate recorded evidence to fit.
