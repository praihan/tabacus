# Research records

Run the [Python helpers](../tabacus_tools/README.md) from `spec/`. Read the
[agenda](research.md) and `research.read_index().brief()` to choose leads.
The index covers unresolved findings, including routine checks. Compare
matches with the [written rules](../tabacus-rules-of-engagement.md) and
[accepted scenarios](../scenarios/) before assigning a number.

## Keep one consequence per folder

Use `findings/NNN-short-slug/`. The session issues numbers and updates
`last-number` on publication. Never lower it or reuse an ID, even when
the inbox empties. A new amount, search size or payment order belongs
with existing evidence unless it changes what a member, reviewer or test
would do. Keep local attempts in ignored `runs/`,
one-off drivers in ignored `scratch/` and only [repeatable searches with a
reason to rerun](experiments/README.md) in `experiments/`.

- `finding.md` is the editable source. Use the title as the digest headline.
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
example = { story_id = "tickets.full_payment_settles_neither_member", event = 2, member_id = 1 }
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
- `example` and optional `control` select different story IDs in this folder.
  A story ID alone picks the ending of an unkeyed story. For a keyed Circle
  supply `group_key`. For a keyed or intermediate moment add both `event` and
  `member_id`. Count attempted actions from one within the Circle, including
  setup and rejection trials. Skip comparisons. Check the selected snapshot.
- `priority` defaults to `normal`. Use `routine` for a useful regression or
  minor consequence. Review can change priority without changing the number.

## When evidence leaves the inbox

Follow [the review skill](../../.agents/skills/tabacus-review/SKILL.md).
Discuss the impact and obtain explicit permission before updating the
specification or removing research. Keep partly covered items under their
original numbers. Retire a folder only after its approved changes pass
verification. Repair links in the agenda, notes and examples. A historical
digest may refer to a retired number. Check the accepted Casebook and Git
history for that example.

## Checks

Use `research.validate_records()` after any record edit, then
`catalog.verify([number], include_open=False)` on changed evidence. Inspect
`issues` and confirm the example and control demonstrate the actual claim.
Keep failing assertions intact. The session close rechecks all open findings,
including routine ones. Candidate execution is explicit and separate from pytest.
