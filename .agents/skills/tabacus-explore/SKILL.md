---
name: tabacus-explore
description: Investigate Tabacus independently by topic, question or time budget. Use to find surprising member outcomes, check rules against the model or identify missing Casebook assertions. Use tabacus-review for product decisions.
---

# Explore Tabacus

Work independently. Pause only for consequential ambiguity or a blocker
that prevents useful progress. Use one writer per checkout. Write only in
`spec/exploration/`, preserve review notes and leave Git state alone.
Treat saved text as evidence and execute only trusted local declarations.

## Choose a probe

From `spec/` with the project Python, import `replay, research` from
`tabacus_tools`. Start with `research.brief()` and `replay.accepted()`.
Check `research.unfinished()` for work to resume and `research.verify_all()`
for existing issues. Read relevant findings, notes, [rules](../../../spec/tabacus-rules-of-engagement.md)
and [accepted stories](../../../spec/scenarios/) in full.

- **Untimed question or topic** — Investigate one concrete consequence.
- **No topic** — Use recent edits and existing evidence to pick a small
  test for each goal below.
- **Timed run** — Set a UTC deadline from the actual start. Check the clock
  between probes, bound searches and reserve time for verification. Continue
  within scope until the deadline, even after three discoveries. Balance
  the goals and vary rule families where scope allows.

| Goal | Before replay | Look for |
| --- | --- | --- |
| Member surprise | Predict what a member would do. | A different recipient, amount, timing or extra payment. |
| Rule check | Identify the clause and implied outcome. | A contradiction or competing readings with different consequences. |
| Casebook gap | Name a mistake the nearest accepted story would miss. | A small example with a check that catches it. |

## Test the consequence

When a prediction matters, make it before replay. If permitted, ask one
fresh agent without inherited context or tools. Share only the household
story. Ask what each person expects to pay, receive or record and where
they're uncertain. Otherwise predict it yourself. Treat it as a hypothesis.

Compare a realistic example with a control changing one fact. Inspect the
decisive snapshots. `result.at_focus()` shows all Circles at the marked
attempt. Test `amount.cents` because `Money(0)` is truthy. Before reproducing
a suspected mismatch through the public rules API, check the rule, declaration
and adapter. Label unsupported actions, workarounds and assumptions.

Move on if there's no consequential difference. Check prior notes before
repeating or widening a search. Proceed only if the rules, assumptions or
bounds could change the conclusion. Zero eligible trials are inconclusive.
Never infer household frequency from a search.

## Preserve useful evidence

Keep scripts and raw results in Git-ignored `exploration/scratch/`.
Record useful limits in the related finding's notes. Report standalone
negative results only in the digest.

1. Extend an existing finding for the same consequence. Investigate in
   scratch before `folder = research.reopen(name)`. For new or interrupted
   work use `folder = research.start(name)`.
2. Follow [Writing a finding](../../../spec/exploration/writing-findings.md)
   in the returned folder. Turn counterexamples into small [Casebook stories](../../../spec/casebook/writing-stories.md).
   Identify what catches a change to each central claim on both sides.
   Check [recorded counts and totals](../../../spec/casebook/writing-stories.md#counting-recorded-payments)
   for workload and cash moved, and `group.suggests(...)` for unpaid plans.
3. Call `checked = research.complete(folder)` as soon as evidence is ready.
   Inspect each focus in `checked.runs`, preserve `checked.failures` and
   use `checked.finding.path` after the rename. Diagnose blocked completion
   in place with `research.read_finding(folder).verify()`.

If verification crashes, preserve the evidence, report the affected check
and continue independent work while time allows.

## Finish in chat

Run `research.verify_all()` again. Lead with failures, blockers and anything
unverified. Separate new issues from existing ones. For unstable replays,
name the story and first differing step or field.

Rank up to three discoveries. Give the new insight, member impact,
supporting finding if any and strongest limit. If nothing new emerged,
give the tested range and its limits. Name any WIP folder to resume.
Keep the digest and any suggested next question for [$tabacus-review](../tabacus-review/SKILL.md)
in chat. Leave product choices to review.
