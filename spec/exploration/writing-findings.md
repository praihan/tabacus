# Research records

Run the [Python helpers](../tabacus_tools/README.md) from `spec/`. Read the
[agenda](research-leads.md) and `research.brief()` to choose leads. The brief
summarizes completed findings in number order. Use `research.list_findings()`
for the same records as Python objects. Compare matches with the
[written rules](../tabacus-rules-of-engagement.md) and
[accepted scenarios](../scenarios/) before starting a new finding.

## Keep one consequence per folder

Check `research.unfinished()` for relevant work in progress. Use
[`research.start("short-slug")`](../tabacus_tools/README.md#starting-and-completing-a-finding)
for a distinct consequence. Start the slug with a lowercase letter.
Use `research.start(8)` to extend 008 when a new amount, search size or
payment order supports the same conclusion. Repeat either call to resume.

Edit the returned folder directly. `WIP-short-slug/` has no number yet.
`WIP-008-scheduled-payment/` keeps its number while out of review.
Preserve existing notes and use relative links within the finding.

Keep one-off drivers in ignored `scratch/` and only [repeatable searches with
a reason to rerun](experiments/README.md) in `experiments/`.

## Write `finding.md`

Start with a TOML header, a title naming the consequence and a short
paragraph that explains why it matters. The paragraph appears in the
brief, so make it understandable on its own. It can wrap across lines.
Leave a blank line before the rest of the finding.

[Finding 008](findings/008-scheduled-payment/finding.md) opens like this.

```markdown
+++
kind = "surprise"
example = "tickets.scheduled_and_refreshed"
control = "tickets.keep_scheduled_recipient"
+++

# Bo’s scheduled payment and Ana’s new instructions leave Cy forwarding $100

Two equally short plans can have different costs once a member has scheduled a
transfer outside the app.
```

- Choose one `kind` from `surprise`, `ambiguity`, `contradiction` or `coverage`.
- Set `example` to a story ID in this folder. Add `control` for a different
  story that clarifies the comparison.

Use whatever headings, short narrative or table best explain the evidence.
The reader only extracts the header, title and opening paragraph. A useful
finding usually covers the following points.

- **Story** — What did the members do?
- **Expectation** — If someone predicted a reaction, say whether it came
  from an independent agent or the author before replay. Label hindsight
  explicitly. Keep uncertainty visible. A prediction is a hypothesis.
- **Rule** — Link the relevant clause and state what it implies.
- **Comparison** — Link the [stories](findings/008-scheduled-payment/cases.py)
  in your folder. Explain the observed result, what changes in the control
  or which mistake the nearest accepted check would miss.
- **Limit** — Identify the assumption or boundary that matters most.

Keep product questions and priorities in the conversation.

## Keep the evidence alongside the finding

Declare deterministic `case_*` [Casebook stories](../casebook/README.md)
in `cases.py`. Give each a unique ID within this finding, explicit dates
and recording times, and an assertion with `expect(...)` or an expected
rejection. Keep useful variations in declaration order.

Mark the decisive attempt in the example and control with exactly one
[`.focus_on(member)`](../casebook/README.md#focus-and-notes) per story.
Choose the action, reusable step or expected rejection in the scenario.
Casebook supplies the Circle and position. Other variations can omit the
focus. Use `.with_note(text)` to explain individual actions.

Use optional `notes.md` for deeper evidence. Append `## YYYY-MM-DD · Research · …`
for a boundary or `## YYYY-MM-DD · Review · …` for a useful comparison.
Keep notes factual. Omit decisions, transcripts and HTML.

## When evidence leaves the inbox

Follow [the review skill](../../.agents/skills/tabacus-review/SKILL.md).
Discuss the impact and obtain explicit permission before updating the
specification or removing research. Keep partly covered items under their
original numbers. Retire a folder only after its approved changes pass
verification. Repair links in the agenda, notes and examples. Keep
`last-number` at the highest issued number even when the inbox empties.
Look up retired examples in the accepted Casebook and Git history.

## Checks

To inspect work in place, use `checked = research.read_finding(folder).verify()`.
It runs the stories twice and keeps the first results in `checked.runs`.
If `checked.blockers` reports an authoring error or inconsistent replay,
diagnose it before review. Check `checked.failures` for unmet expectations.

Call `checked = research.complete(folder)` when ready. It verifies the
current files, raises `ValueError` on blockers and leaves blocked work
under `WIP-`. Otherwise the folder loses the prefix and new findings get
a permanent number. Use `checked.finding.path` for links.

Inspect `checked.for_review()` on the returned verification. It selects
reproducible failures or, if all stories pass, the example and optional
control. Keep failing assertions intact. Confirm the selected stories
demonstrate the claim.

After an approved review, inspect `research.verify_all()` for issues
across completed findings. It skips work in progress. Research execution
is separate from pytest.
