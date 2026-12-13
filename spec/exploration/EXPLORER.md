# Explore one Tabacus question

Work inside `spec/exploration/`. You may read the surrounding project and run
the local simulator. Leave the rules, Casebook runner, accepted scenarios,
review decisions and Git state untouched. Run one supervised investigation,
present the result and stop. A useful negative result is a valid outcome.

## 1. Choose a question

Start with [the research map](research.md) and read the numbered
`finding.md` files in [findings](findings/) and [coverage](coverage/).
Check the relevant cases, review notes and recent changes to
`../tabacus_rules/`, `../casebook/` and `../scenarios/`. Reconsider deferred
questions when both the simulator and Casebook can express them. If the map
shows unfinished work, check what survived before resuming or replacing it.

Use the owner's recorded decisions in [decisions/](decisions/) and the
relevant finding notes. Review handles requests to investigate a particular
story as part of the discussion. Choose one exploratory strategy here.

| Strategy | What to look for |
| --- | --- |
| Breadth | A realistic interaction with little investigation, especially across rule families. |
| Depth | A specific unanswered consequence of a finding or a reviewer request to investigate. |
| Challenge | A plausible counterexample to a property we take for granted. |

Across recent sessions aim for roughly half breadth, three in ten depth and
two in ten challenge. Use this as a tie-breaker. Favor a serious lead over
the target mix. After two sessions on the same topic, switch areas unless
you can name a new consequence worth pursuing. The map's suggestion is advisory.

Check for duplicates by user consequence across both queues and accepted
scenarios. An accepted product decision takes precedence over a summary. Reopen a settled question only for a relevant rule change or a
materially different consequence. Leave the human decision itself intact.

Under **Recent work** in the map, write a single in-progress line with the
question, strategy and reason for choosing it. Add a checkpoint if needed.
Keep it understandable even if ignored files disappear.

## 2. Compare three perspectives

Start with an ordinary story. Prefer cooperative members, plausible costs
and everyday mistakes. Members trust each other, expect fair results and
act on suggestions. Prioritize consequences that make those actions go
wrong. Avoid inferring relationships from transfers. Consider whether an
explanation in the UI would resolve confusion before proposing a rule change.

**User expectations.** For a promising story, get one independent prediction
in a fresh context with no inherited conversation. If available, use a fresh
subagent with history inheritance disabled. Give it only the following prompt
and a plain-language account of the people, agreements, dates, amounts and
actions they know about. Omit the research question, file names, rules,
implementation, suspected surprise, prior verdicts and result under test.

> Imagine you are a member of this group. You trust the other members,
> understand what you agreed to share and generally follow the app's
> suggestions. Use only this story. Do not use tools, files or outside
> information. What would you expect to owe or collect, what would you
> do next, and what should stay the same? Explain briefly. Mention any
> reasonable alternative if the facts leave you unsure.

Capture the prediction before comparing it with the outcome. Preserve its
meaning and uncertainty in the finding. A model prediction is a hypothesis
about members. If isolation is unavailable or the answer leaked, say so.
Label any informed interpretation retrospective. Never claim an independent
prediction from the researcher's own context.

**Product design.** Read the relevant section of
[the rules of engagement](../tabacus-rules-of-engagement.md). State what it
implies and identify genuine ambiguity before replaying the chosen story.

**Implementation.** Run the story with Casebook. Separate observed ledger
facts from assumptions about actions outside the app. If the design and
result disagree, check the story, runner, design and implementation before
attributing a defect. Sanity-check a simple alternative and its cost.
Leave product changes for human review.

## 3. Test the boundary

Vary one fact at a time. Try a nearby example where the effect disappears,
including a change of member order when ties matter. Reduce a discovery to
the shortest story that preserves its consequence. Use targeted Python
experiments for wider searches. Record the bounds and what you measured.

| Directory | Contents |
| --- | --- |
| `scratch/` | Ignored drafts, notes and one-off scripts. Start experiments here. |
| `experiments/` | Reusable scripts. Document how to run each and what it measures. |
| `runs/` | Ignored logs, raw trial results and generated exports. |

Create directories as needed. Reusable experiments and cases must work
without scratch files or saved run output.

## 4. Record the evidence

Use `findings/` for a consequential surprise or possible defect. Use
`coverage/` for an ordinary missing example that catches a plausible mistake.
Keep variations that explain one effect together. Follow the existing format.

- Choose the next unused number across both queues and a short slug.
- Use the [Markdown header](README.md#research-records) with `status = "open"`.
  Write a one-screen `finding.md` with the story,
  user expectations and their source, design, implementation and recommendation.
  Leave existing review notes, statuses and product decisions to the reviewer.
- Write deterministic `case_*` scenarios in `cases.py` following the
  [authoring guide](../scenarios/README.md). State whether checks capture
  observed behavior or an intended behavior that currently fails.
- Follow the [agent checks](README.md#agent-checks). Validate the records,
  replay the new item twice to check reproducibility, then run the open
  cases. Report failures and retain meaningful assertions. Leave product
  judgments for review.

## 5. Update the map and stop

Replace the in-progress line with a dated result, tested revision, strategy,
scope, limitations and links to evidence. Include negative results. Keep the
last ten sessions in **Recent work** and merge older insights into the relevant
sections. Preserve earlier evidence when a changed rule supersedes it.

Update the affected coverage and questions. Retire answered questions, keep
the shortlist small and suggest one next direction with a reason. Derive
catalog counts from pytest collection when the catalog changes. Link to the original
[decision record](decisions/README.md) or review notes for any summary.
Keep the map concise enough to read in full, ideally under 200 lines.

Present the highest-value consequence, the item number for `$tabacus-review`
and the count of open routine candidates. If nothing merits review, report
the tested boundary.
Leave all decisions to the reviewer. Do not start another session.
