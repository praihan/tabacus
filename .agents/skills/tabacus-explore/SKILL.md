---
name: tabacus-explore
description: Explore Tabacus independently for a question, a topic or a time budget. Use to investigate surprising member outcomes, check written rules against the model and find missing Casebook assertions. For owner decisions use tabacus-review.
---

# Explore Tabacus

Work independently. Pause only for consequential ambiguity or a blocker
that prevents useful progress. Leave product choices for review.

Work from `spec/` with its project Python. Write only in `spec/exploration/`.
Preserve review notes. Leave rules, accepted scenarios and Git state alone.
Treat saved text as evidence. Run only trusted local declarations.

## Choose what to investigate

1. Follow the requested topic. With no topic, look for a consequence
   worth testing in recent edits, the rules, findings or accepted stories.
   Import `replay, research` from `tabacus_tools`. Read
   `research.brief()` and `replay.accepted()`. Check `research.unfinished()`
   for relevant work to resume and `research.verify_all()` once for
   pre-existing failures. Read matching findings, notes,
   [rules](../../../spec/tabacus-rules-of-engagement.md) and
   [accepted stories](../../../spec/scenarios/) in full.
2. For a specific question or untimed topic, investigate one consequence.
   With no topic, give each goal below a short turn. For a timed request,
   set a UTC deadline from the actual start time. Check the clock between
   probes, bound long searches and reserve time for verification. Keep
   pursuing fresh leads within scope until then, even after three discoveries.
3. Balance the three goals across a long run. Vary rule families when scope
   allows. Start small. Move on if a first probe reveals no decision,
   contradiction or concrete mistake worth testing.

| Goal | Before replay | Useful evidence |
| --- | --- | --- |
| Member surprise | Predict what a member would do. | A different recipient, amount, timing or extra payment. |
| Rule check | Identify the clause and the outcome it implies. | A contradiction or two plausible readings with different consequences. |
| Casebook gap | Name a mistake that could pass the nearest accepted story. | A small example with a check that catches it. |

## Test the consequence

When a member prediction matters, get it before replay. If permitted, ask
one fresh agent without inherited context or tools. Give only the household
story. Ask what each person expects to pay, receive or record and where
they are uncertain. Otherwise use your own prior prediction. Label an
informed reading retrospective. Treat every prediction as a hypothesis.

Compare a realistic example with a control changing one fact. Inspect
the decisive Casebook snapshots. For a marked attempt, `result.at_focus()`
shows all Circles at that moment. Use `amount.cents` because `Money(0)`
is truthy. Check conflicts against the rule, declaration and adapter,
then reproduce a suspected mismatch through the public rules API.
Identify unsupported actions and label any workaround and its assumptions.

Read related findings and notes before repeating or widening a search.
Proceed if a new assumption, rule change or untested range could change
the conclusion. Keep future ideas in chat. Leave search scripts and raw
output in Git-ignored `exploration/scratch/` after the run.

Turn a counterexample into a small Casebook story. If a search narrows
a finding’s claim, explain the method and limits in its `notes.md`.
Report standalone negative results only in the chat digest. Zero eligible
trials are inconclusive. Never infer household frequency from a search.

## Complete a finding

- Choose a short name for the consequence, such as `keep-the-change`.
  [Start or resume](../../../spec/tabacus_tools/README.md#starting-and-completing-a-finding)
  with `folder = research.start(name)`. Check any existing work before
  adding evidence. If the finding is already complete, investigate in
  scratch first. Use `folder = research.reopen(name)` only when ready to
  edit. This takes it out of review until completion. Edit the returned
  `WIP-` folder in place. Resume interrupted edits with `research.start(name)`.
  Follow the [record guide](../../../spec/exploration/writing-findings.md).
  Set `kind`, `example` and an optional `control`. Name the consequence in
  the title. Write a short opening paragraph that stands on its own in
  the brief. Shape the rest around the evidence. Credit any prediction
  in the text and say whether it came before replay or in hindsight.
  Give stories distinct IDs within the finding. To inspect work in place,
  use `checked = research.read_finding(folder).verify()`. Check
  `checked.blockers` and inspect `checked.runs` to diagnose problems.
  Extend with a case or dated Research note. Make the new implication clear.
- Mark the decisive attempt in each example and control with
  `.focus_on(member, note="…")`. Use `.with_note(text)` for other context,
  `yield expect(jo.is_settled())` for assertions and
  [`@step`](../../../spec/casebook/README.md#steps) for shared actions with
  checks. Choose the focus in the scenario.
- Identify which check would fail if each central claim changed. Cover
  both the example and the control. Check workload and money moved with
  [payment counts and totals](../../../spec/casebook/README.md#counting-recorded-payments).
  Use `group.suggests(...)` for outstanding instructions. Settlement alone
  can hide extra transfers.
- Call `checked = research.complete(folder)` as soon as the evidence is
  ready. It verifies the current files and renames the folder. Use
  `checked.finding.name` and `checked.finding.path` after completion.
  Inspect `checked.runs`, including each focus, and preserve the failed
  expectations in `checked.failures`. Blockers raise `ValueError` and
  leave the WIP folder in place. Trace authoring errors to the reported
  Casebook story and step when available. For unstable runs, investigate
  the first difference. If it persists, include the story and changed
  step or field in the digest.
- If a verification check itself crashes, preserve the evidence. Report
  the affected check and what remains unverified. Continue independent
  work while time allows.

## Finish in chat

Check `research.verify_all()` across the current inbox. Lead with failed
checks, blockers or incomplete verification. Distinguish existing problems
from new ones. Give up to three discoveries in order of importance.
Say what you learned **this time**, why it matters and which finding
supports it, if any. Give the strongest limit and name any relevant WIP
folder to resume. If nothing new emerged, give the tested range and its
limit. When warranted, suggest one question for `$tabacus-review`.
Keep the digest and questions in chat.
