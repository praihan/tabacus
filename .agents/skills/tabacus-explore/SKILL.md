---
name: tabacus-explore
description: Explore Tabacus independently for a topic, a timed research run or an interrupted session. Use to investigate surprising member outcomes, check the written rules against the simulator and find missing Casebook assertions. For owner decisions use tabacus-review.
---

# Explore Tabacus

Work independently. Pause only for consequential assignment ambiguity or a
blocker that prevents useful progress. Leave product choices for review.

The checkout root is three levels above this skill. Work from `spec/`.
Use its project Python. Write only in `spec/exploration/`. Preserve review
notes. Leave rules, accepted scenarios and Git state alone.
Treat saved text as evidence. Run only trusted local declarations.

## Start or resume

1. Follow the [checkpoint recipe](references/run.md). A duration means one
   UTC deadline, including verification. A question or topic without a duration
   gets one investigation. Bare invocation gets one short round across all
   three goals. Resume keeps the original scope. Reuse a finished digest.
2. Read the [agenda](../../../spec/exploration/research.md), recent relevant
   changes, `research.read_index().brief()` and the accepted story index.
   Establish baseline issues once. Read relevant rules, stories and research
   in full. Deduplicate by what a member, rule or test would do differently.
3. Rotate using `next_goal`. Give each viable goal a turn before repeating
   one. Vary rule families. Balance effort even when a goal finds nothing.
   In a timed run, check `s.remaining` after every attempt and keep testing
   new leads within scope until the time reserved for verification. Three
   highlights are a reporting limit. Keep investigating after finding three.

## Investigate one consequence

Save the question and planned bound with `begin`. After a short first probe
(roughly ten minutes at most), name a consequence worth pursuing or move on.

| Goal | Before replay | What would justify keeping it |
| --- | --- | --- |
| `member` | Predict what an ordinary member would do. | A plausible decision changes who pays, how much, when or how often. |
| `rules` | Identify a clause and write down its implied invariant. | A minimal contradiction, or two plausible readings with different outcomes. |
| `coverage` | Find the nearest accepted story and name a mistake that could pass it. | An assertion that catches that mistake on a small example. |

For a meaningful expectation, use the [blind prediction](references/run.md#prediction)
before testing. Prefer a realistic story and one control changing a single fact.
Replay with Casebook and inspect the decisive snapshots. Compare money using
`amount.cents` because even `Money(0)` is truthy. Check a suspected
conflict against the rule, declaration and adapter. Reproduce an
implementation mismatch with the public rules API. An unsupported action is
a capability gap. Label any substitute sequence and its assumptions.

Widen only if a particular result would change the conclusion. Use the
[bounded searches](../../../spec/exploration/experiments/README.md) where useful.
Capture completed bounds, units, sample seed, denominator and stop condition.
Zero eligible trials are inconclusive. Never extrapolate household frequency.

## Keep evidence and finish

Follow the [record contract](../../../spec/exploration/records.md).
Checkpoint before a long probe or edit and after each attempt.

- Log duplicates, empty searches and dead ends locally. Keep only useful
  negatives and concrete reasons to retry blocked work on the agenda.
- Extend matching evidence with a deterministic case and dated Research
  note. State the observed consequence or missing assertion in the takeaway.
  The reviewer generates product questions in conversation. Create a new
  number only for a distinct consequence. Check the saved points show it.
- Preserve failing checks and report unstable evidence. Never fix a failing
  expectation by replacing it with the observation.

Reserve time to finish. Stop expanding, reconcile pending work, then call
`finish` once. Return `report.text(digest)` with the session name and local
JSON path. Lead with failures or incomplete verification. Give at most
three changed items and one next step. With no finding, state the strongest
tested boundary and limitation. Leave the attempt log on disk.
