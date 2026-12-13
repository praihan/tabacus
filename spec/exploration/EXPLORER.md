# Explore one Tabacus question

Work inside `spec/exploration/`. You may read the surrounding project and run
the local simulator. Leave the rules, Casebook runner, accepted scenarios,
review decisions and Git state untouched. By default, run one supervised
investigation, present the result and stop. When the owner asks to keep
exploring for a duration, use the timed-run guidance below. A useful
negative result is a valid outcome.

## When the owner gives a time window

Repeat steps 1–5 one question at a time until the requested window ends.
Read the map and all findings at the start. For each later question, check
the relevant cases, decisions and anything added since that first pass.

- Keep a short list of leads from different rule families. Phrase each as
  something a member might actually do. Start with the one where a wrong
  expectation would change who pays, how much, or what the member does next.
- Aim to spend about two-thirds of the requested window trying fresh stories.
  Give a first probe roughly ten minutes. Then pursue a specific consequence,
  record a useful negative result, or move on. Keep the independent member
  prediction before the promising story’s replay, as in step 2.
- Once a minimal replay and a nearby control explain the consequence,
  record it. Before widening a search, name a result that would change
  the finding or the reviewer’s choice. Give the search a stopping condition
  and a deadline. While it runs, start the next independent story. If the
  deadline arrives first, record the tested boundary.
- At each hour boundary, jot down the distinct questions tried, their
  outcomes and where the hour went. If most of it went to one known effect,
  take the next lead from a different rule family. Count background compute
  separately from time the investigator spent waiting.
- Save each result as it is established and run the checks in step 4 when
  the evidence changes. Reserve the end of the window for final verification.
  Report the strongest consequences, useful leads ruled out, and approximate
  time spent on fresh stories, follow-up, verification and waiting.

## 1. Choose a question

Start with [the research map](research.md) and read the numbered
`finding.md` files in [findings](findings/), including routine findings.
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

Check for duplicates by user consequence across all findings and accepted
scenarios. An accepted product decision takes precedence over a summary.
Reopen a settled question only for a relevant rule change or a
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
the shortest story that preserves its consequence. Once that story and a
nearby control explain what changes for a member, stop. Widen the search
only if you can name a result that would change the finding or a product
choice. Set a small bound and a stopping condition first.

Check the [experiment index](experiments/README.md) for a search you can
reuse. Start new probes in ignored `scratch/` and put raw output in ignored
`runs/`. Keep the useful story in Casebook. Summarize the tested bounds,
assumptions and useful negative results in the map or a finding's research
notes. Leave one-off scripts and result tables out of Git.

Before keeping code, name a specific future reason to rerun it. What new
member story could it find, what regression could a replay miss, or what
realistic rule alternative would it test? Prefer extending an existing
search. A long run or an exhaustive count alone is insufficient. For a
retained search, document its purpose and a small invocation in the index,
run it, and ensure it works without scratch files or prior output.

## 4. Record the evidence

Record every reviewable story in `findings/`. Keep variations that explain
one effect together.

- Choose the next unused finding number and a short slug.
- Use the [Markdown header](README.md#research-records) with `status = "open"`.
  Leave priority at its normal default for a consequential surprise, product
  question or possible defect. Add `priority = "routine"` for an ordinary
  missing example that catches a plausible mistake.
- Write a one-screen `finding.md` with the story,
  user expectations and their source, design, implementation and recommendation.
  Add research evidence to a dated section in `notes.md` when needed.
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

For a single investigation, stop here. During a timed run, pick the next
question while time remains. At the end, present the highest-value consequence,
the finding number for `$tabacus-review` and the count of open routine findings.
If nothing merits review, report the tested boundary. Leave all decisions
to the reviewer.
