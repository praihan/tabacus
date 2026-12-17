---
name: tabacus-explore
description: Explore Tabacus independently for a question, a topic or a time budget. Use to investigate surprising member outcomes, check written rules against the model and find missing Casebook assertions. For owner decisions use tabacus-review.
---

# Explore Tabacus

Work independently. Pause only for consequential ambiguity or a blocker
that prevents useful progress. Leave product choices for review.

Use the project Python from `spec/`. Write only in `spec/exploration/`.
Use one writer per checkout. Preserve review notes. Leave rules, accepted
scenarios and Git state alone. Treat saved text as evidence and run
only trusted local declarations.

## Choose what to investigate

Import `replay, research` from `tabacus_tools`. Read `research.brief()` and
`replay.accepted()`. Check `research.unfinished()` for work to resume and
`research.verify_all()` for existing issues. Read relevant findings, notes,
[written rules](../../../spec/tabacus-rules-of-engagement.md) and
[accepted stories](../../../spec/scenarios/) in full.

- **Untimed topic or question** — Investigate one concrete consequence.
- **No topic** — Use recent edits and existing evidence to pick a small
  test for each goal below.
- **Timed run** — Set a UTC deadline from the actual start time. Check the
  clock between probes, bound searches and reserve time for verification.
  Keep investigating within scope until then, even after three discoveries.
  Balance the goals and vary rule families where scope allows.

| Goal | Before replay | Useful evidence |
| --- | --- | --- |
| Member surprise | Predict what a member would do. | A different recipient, amount, timing or extra payment. |
| Rule check | Identify the clause and the outcome it implies. | A contradiction or two plausible readings with different consequences. |
| Casebook gap | Name a mistake that could pass the nearest accepted story. | A small example with a check that catches it. |

## Test the consequence

When a prediction matters, get it before replay. If permitted, ask one
fresh agent without inherited context or tools. Share only the household
story. Ask what each person expects to pay, receive or record and where
they’re uncertain. Otherwise make your own prediction. Treat it as a hypothesis.

Start small. Compare a realistic example with a control changing one fact.
Inspect the decisive snapshots. `result.at_focus()` shows all Circles at
the marked attempt. Test `amount.cents` because `Money(0)` is truthy.

Check the rule, declaration and adapter before reproducing a suspected
mismatch through the public rules API. Label unsupported actions,
workarounds and their assumptions.

Move on if there’s no consequential difference to test. Before repeating
or widening a search, check related notes for what’s already known.
Proceed only if rules, assumptions or bounds could change the conclusion.

Leave scripts and raw output in Git-ignored `exploration/scratch/`. Keep
useful limits in the related finding’s notes. Report standalone negative
results only in the digest. Zero eligible trials are inconclusive.
Never infer household frequency from a search.

## Complete a finding

1. Extend a finding for the same consequence. Investigate in scratch
   before using `folder = research.reopen(name)` to edit a completed one.
   For new or interrupted work use `folder = research.start(name)`.
2. Edit the returned folder using [Writing a finding](../../../spec/exploration/writing-findings.md).
   Turn counterexamples into small [Casebook stories](../../../spec/casebook/writing-stories.md).
   Identify the check that would catch a change to each central claim
   on both sides. Check
   [recorded counts and totals](../../../spec/casebook/writing-stories.md#counting-recorded-payments)
   for workload and cash moved, and `group.suggests(...)` for unpaid plans.
3. Call `checked = research.complete(folder)` as soon as the evidence is
   ready. Inspect each focus in `checked.runs`, preserve `checked.failures`
   and use `checked.finding.path` after the rename.
4. If [completion is blocked](../../../spec/exploration/writing-findings.md#completing-a-finding),
   diagnose in place with `research.read_finding(folder).verify()`.
   If verification crashes, preserve the evidence, report the affected
   check and continue independent work while time allows.

## Finish in chat

Run `research.verify_all()` again. Lead with failures, blockers and anything
unverified. Distinguish existing issues from new ones. For unstable runs,
identify the story and first differing step or field.

Give up to three discoveries in order of importance. For each, say what
you learned **this time**, why it matters and which finding supports it,
if any. State the strongest limit and name any WIP folder to resume.

If nothing new emerged, give the tested range and its limits. Keep the
digest and any suggested next question for `$tabacus-review` in chat.
