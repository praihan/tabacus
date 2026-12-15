# Research records

Run the [Python helpers](../tabacus_tools/README.md) from `spec/`. Read the
[agenda](research.md) and `research.read_index().brief()` to choose leads.
The index covers unresolved findings, including routine checks. Compare
matches with the [written rules](../tabacus-rules-of-engagement.md) and
[accepted scenarios](../scenarios/) before assigning a number.

## Keep one consequence per folder

Use [`research.draft("short-slug")`](../tabacus_tools/README.md#publishing-a-finding)
for a distinct consequence. Extend an existing finding with `research.draft(8)`
when a new amount, search size or payment order supports the same conclusion.
Edit the returned copy in `scratch/drafts/`. Write links relative to the
published folder, `findings/NNN-short-slug/`.

Keep one-off drivers in ignored `scratch/` and only [repeatable searches with
a reason to rerun](experiments/README.md) in `experiments/`.

- `finding.md` is the editable source. Name the consequence in the title.
  Keep the story to a paragraph and each section to one or two sentences.
  Link the rule and evidence. End with the consequence or missing assertion.
  The reviewer synthesizes questions from these facts during the conversation.
- `cases.py` declares deterministic `case_*` [Casebook stories](../casebook/README.md).
  Include an assertion or expected rejection in each. Use explicit IDs, dates
  and recording times. Keep all useful variations in declaration order.
- Optional `notes.md` holds deeper evidence. Append `## YYYY-MM-DD · Research · …`
  for a boundary or `## YYYY-MM-DD · Review · …` for a useful comparison.
  Keep notes factual. Omit generated questions, decisions, transcripts and HTML.

Use [008](findings/008-scheduled-payment/finding.md) as a worked example.
For a check without a prediction, the minimal shape is
```markdown
+++
areas = ["payments", "settlement"]
kind = "coverage"
example = "tickets.full_payment_settles_neither_member"
+++

# Ana pays a full suggestion and still owes $50

Ana owes $60 for tickets. She sends Cy the suggested $10.

## Rule
Members can pay in any order. [Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison
Ana still owes $50 and Cy can collect $10. Paying Dev $50 first settles Dev. [Replays](cases.py)

## Limit
No other entry intervenes.

## Takeaway
Check both balances and the remaining payment instructions.
```

## What the fields mean

- Pick one `kind` from `surprise`, `ambiguity`, `contradiction` or `coverage`.
  Areas are `groups`, `expenses`, `splits`, `payments` and `settlement`.
- Add `expectation_source` (`independent`, `author` or `retrospective`)
  together with `## Expectation` immediately before `## Rule`. State whose
  prediction it was and any uncertainty. A model prediction is a hypothesis.
- `example` and optional `control` name different stories in this folder.
  Give each selected story exactly one [`.focus_on(member)`](../casebook/README.md#focus-and-notes)
  in `cases.py`. Choose the decisive action, reusable step or expected
  rejection in the scenario. Casebook supplies the Circle and position.
  Other variations can omit the focus. Use `.with_note(text)` for context
  and `expect(...)` to check the claim. See the
  [scheduled payment comparison](findings/008-scheduled-payment/cases.py).
- `priority` defaults to `normal`. Use `routine` for a useful regression or
  minor consequence. Review can change priority without changing the number.

## When evidence leaves the inbox

Follow [the review skill](../../.agents/skills/tabacus-review/SKILL.md).
Discuss the impact and obtain explicit permission before updating the
specification or removing research. Keep partly covered items under their
original numbers. Retire a folder only after its approved changes pass
verification. Repair links in the agenda, notes and examples. Keep
`last-number` at the highest issued number even when the inbox empties.
Look up retired examples in the accepted Casebook and Git history.

## Checks

Call `checked = research.publish(folder)` as soon as a draft is ready.
This replays the draft twice and updates `last-number` for new findings.
Inspect `checked.issues` and the returned replays. Confirm the example and
control demonstrate the claim. Keep failing assertions intact.

After an approved review, inspect `catalog.verify().issues` across the whole
inbox, including routine findings. Pass any surviving edited numbers to
`catalog.verify(changed_numbers)` to check those twice in the same pass.
Research execution is separate from pytest.
