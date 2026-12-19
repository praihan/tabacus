# Tabacus viewer

The viewer turns recorded [Casebook results](../../casebook/results.py) into
one offline HTML fragment. Readers can explore the replay directly or follow
a story, inspect the event behind a chapter and return to that chapter.

Start with the [public API](__init__.py). Pass original runs or labeled
[`Case` objects](_presentation.py) to `render()`. For a verified finding,
`render_finding()` selects the runs through [`for_review()`](../research.py)
and calls the same renderer. Blocked findings cannot be presented.
Reproducible failures open on the failed checks without guidance.

See [Rent](examples/rent.py) for comparing cases, [Settlement](examples/settlement.py)
for a guided story and the [authoring guide](../../../.agents/skills/tabacus-explain/references/viewer.md)
for choosing focuses, interpretations and receipt comparisons.

## Architecture

**Python decides what the reader can see. JavaScript manages the current
selection and interactions. CSS controls how the result looks.**

```mermaid
flowchart TD
    accTitle: How a walkthrough reaches the reader
    accDescr: Python uses the original runs and optional guidance to produce one offline document. Browser controls select prebuilt content and optionally save the selection.
    runs[Recorded runs] --> timeline[Timeline per run]
    guidance[Optional guidance] --> destinations[Chapter destinations]
    timeline --> destinations
    timeline --> components[Python and htpy components]
    destinations --> components
    components --> document[HTML with embedded CSS and JavaScript]
    document --> view[Chapter or replay]
    controls[Reader actions] --> selection[Browser selection]
    selection -->|Show matching content| view
    selection <--> bookmarks[Optional host bookmarks]
```

## Where a change belongs

| Concern | Start here |
| --- | --- |
| Financial rules and balances | [Tabacus rules](../../tabacus_rules/__init__.py) |
| What ran, what happened and which checks passed | [Casebook](../../casebook/results.py) |
| Attempts, checks and exact chapter destinations | [Timeline](_timeline.py) and [chapters](_chapters.py) |
| Changes to accounts and suggested payments | [Comparisons](_changes.py) and [formatting](_formatting.py) |
| What changed and whose experience it explains | [Summary](components/summary.py) and [subject selection](_chapters.py) |
| HTML for the replay, checks and illustrations | [htpy components](components/) and [assembly](_render.py) |
| Which case, Circle, event, member and section to show | [Navigation](assets/navigation.js) |
| DOM updates, open details and keyboard focus | [Controller](assets/viewer.js) |
| What the host saves and what can resume | [Bookmarks](assets/bookmarks.js) |
| Layout, theme and narrow screens | [Replay CSS](assets/viewer.css) and [chapter CSS](assets/chapters.css) |

Keep the original `RunResult` objects. Each Circle starts at event zero.
Every attempt adds an event, including a rejected edit. Checks attach to
the current event in their Circle. Keep the recorded facts, Casebook
commentary and [AI interpretation](../../../.agents/skills/tabacus-explain/SKILL.md) distinct.

## Following a correction

In [Utilities](examples/expenses.py), a split correction at event 6 changes
Jo’s electricity share from $30 to $45 and internet from $20 to $30.
Python renders two versions of each affected [expense](components/expenses.py).
Groceries keep one row. Each [receipt](components/history.py) retains its
original figures. One [account version](components/members.py) supplies the
balance, details and [header](components/ledger.py) for the same event range.

JavaScript shows rows from `data-from` up to but excluding `data-until`.
Changing perspective updates the account and personal shares. The subject
of **What changed?** follows the review focus, then the originating chapter,
then the event itself. Changing accounts leaves the explanation in place.

## What to protect

- Give each component one Python renderer. Pass only navigation metadata
  alongside the HTML. Escape names, IDs and prose. Only bundled assets supply code.
- Keep the originating chapter separate from the replay selection. Direct
  replay can resume a compatible older bookmark. A changed focus or failure
  takes priority. Guided stories and open ledger rows require the same source
  and rendered content, including destinations. Styling and scripts can change.
- Restoring a bookmark never writes one back. The viewer works without a host
  and skips saves of 16 KiB or more.
- Run [the development checks](../../README.md#development) including
  `just viewer-browser`. From `spec/`, `python -m tests.tabacus_tools.viewer_samples`
  measures complete fragments. A replay over 1,000,000 UTF-8 bytes raises an
  error. Many corrections affecting many bills can still reach that limit.
