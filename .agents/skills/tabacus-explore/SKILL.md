---
name: tabacus-explore
description: Investigate Tabacus independently by topic, question or time budget. Use to find surprising member outcomes, check rules against the model or identify missing Casebook assertions. Use tabacus-review for product decisions.
---

# Explore Tabacus

Use one writer per checkout. Write only in `spec/exploration/`.
Preserve review notes and Git state. Execute only trusted local declarations.

## Start

From `spec/` with the project Python, import `replay, research` from `tabacus_tools`.
Check `research.unfinished()` and `research.verify_all()` for a baseline.
Start with the named finding or use `research.brief()` to survey the collection.
Find [accepted stories](../../../spec/scenarios/) by ID and title in `replay.accepted()`.
Read the relevant [design topics](../../../spec/design/README.md#topics),
including any [usage assumptions and design priorities](../../../spec/design/README.md#reading-the-specification).

Use a fresh subdirectory of `exploration/scratch/` for each run's scripts,
raw results and temporary files.

- **Untimed question or topic** — Investigate one concrete consequence.
- **No topic** — Test one question per goal below.
- **Timed run** — Work until the UTC deadline calculated from the actual
  start. Check time between questions and reserve time for verification
  and cleanup.
  Favor distinct questions across rule families, member perspectives
  and combinations of actions within scope.

## Choose the next question

Prioritize questions that affect what members do or understand in the
situations the design targets. If a surprise depends on unusual timing
or coordination, try the everyday workflow first. State what has to
change for the surprise to occur. Check rule discrepancies across the
full scope of the rule, even in unusual situations.

| Goal | Before replay |
| --- | --- |
| Member surprise | Predict what someone expects to pay, receive or record. |
| Rule discrepancy | Identify the relevant clause and its implied outcome. |
| Casebook gap | Name a mistake the nearest accepted story would miss. |

When useful and permitted, ask one fresh agent without inherited context
or tools to predict from the story alone. Otherwise predict it yourself.
Treat predictions as hypotheses.

### Know when to move on

Compare a small, realistic example with a control changing one fact.
Move on once you understand the consequence.

**Before widening a search or revisiting a finding, name a result that
would change its interpretation or importance.** Proving that no tie-break
can prevent an extra payment may matter. Finding a larger payment with
the same explanation rarely does.

Prefer short arguments and counterexamples. Give expensive searches a
time budget and stopping condition. Run them in the background while
investigating independent questions.

Reserve comprehensive coverage analysis and exhaustive searches for
explicit requests or questions that require completeness.

## Establish the evidence

Screen with the public rules API and reproduce discoveries in Casebook.
Compare outcomes with `casebook.reporting.render_summary(result)`. Use
`render_trace(result)` for decisive actions and checks, then inspect the
relevant snapshots, declarations and notes for assumptions and limits.
Test `amount.cents` because `Money(0)` is truthy.

Before reporting a model discrepancy, check the rule, declaration, adapter
and public API. Label assumptions, unsupported actions and workarounds.
Zero eligible trials are inconclusive. Never infer how often a situation
arises in practice from a search.

Separate observed outcomes from predictions about what members would see
or understand. The research viewer alone cannot establish how Tabacus
presents an outcome to members.

## Decide what to keep

Apply the [inbox criteria](../../../spec/exploration/README.md#what-belongs-in-the-inbox).
What action could this evidence justify? For a coverage gap, explain
why the undetected error would matter. Extend an existing finding when
the same decision would address both consequences.

Report interesting observations that warrant no action in the digest only.
A useful investigation can end without a new finding.

## Preserve the finding

Investigate in the run's scratch directory before
`folder = research.reopen(name)`. For new or interrupted work use
`folder = research.start(name)`.

Follow [Writing a finding](../../../spec/exploration/writing-findings.md).
When extending a finding, reassess the title, summary, example and control.

Check central claims on both sides. Use [recorded counts and totals](../../../spec/casebook/writing-stories.md#counting-recorded-payments)
for workload and cash moved, and `group.suggests(...)` for unpaid plans.

Run `ruff check`, `ruff format --check` and `ty check` on changed stories
before `checked = research.complete(folder)`. Read the summaries of all
`checked.runs`, preserve `checked.failures` and use `checked.finding.path`
after the rename.

Diagnose blocked completion with `research.read_finding(folder).verify()`.
Preserve evidence after crashes and continue independent work.

## Verify and clean up

Run the [applicable project checks](../../../spec/README.md#development).
Compare the final findings check with the baseline. `just check` includes
this step. Call `research.verify_all()` separately only if it didn't run.

Once checks and background jobs finish, clean up only this run's scratch
directory. Keep what pending reviews, unfinished work or failure diagnosis
still need, including linked drafts, original replays and their inputs.
If in doubt, keep the file. Remove other artifacts such as test copies,
caches, duplicate snapshots and obsolete search results. Remove empty
subdirectories and the run directory if empty. Verify that retained
links still resolve.

## Finish in chat

Lead with failures, blockers and unchecked work. Distinguish new issues
from existing ones. For unstable replays, name the story and first differing
step or field. List unfinished folders and mention any retained scratch
material, its location and why it is still needed.

Rank up to three discoveries by member impact. Give the insight and
strongest limit. Link any saved finding and link directly to the story
when it differs from the default example.
Report standalone negative results and tested limits only in the digest.

Keep suggested questions for [$tabacus-review](../tabacus-review/SKILL.md) in chat.
Leave product decisions to review.
