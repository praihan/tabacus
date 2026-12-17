# Research records

Run the [Python helpers](../tabacus_tools/README.md) from `spec/`.
`research.brief()` lists completed findings alphabetically by name. Use
`research.list_findings()` for the same records as Python objects.
Compare matches with the
[written rules](../tabacus-rules-of-engagement.md) and
[accepted scenarios](../scenarios/) before starting a new finding.

## Keep one consequence per folder

Choose a short name that describes the consequence, such as
`keep-the-change`. Start with a lowercase letter. Use lowercase
letters and digits, with single hyphens between words. The `wip-` prefix
is reserved to avoid collisions with `WIP-` folders. The name must be
unique among current findings, including unfinished ones.

Check `research.unfinished()` before [starting work](../tabacus_tools/README.md#starting-and-completing-a-finding).
Use one writer per checkout.

- `research.start("keep-the-change")` creates or resumes
  `WIP-keep-the-change/`. A completed finding with that name stays
  in review and the call raises `ValueError`.
- `research.reopen("scheduled-payment")` takes a completed finding out of
  review. Use it when a new amount, search size or payment order supports
  the same conclusion. Resume interrupted edits with `research.start("scheduled-payment")`.

Edit the returned folder directly. Preserve existing notes and use
relative links within the finding.

## Write `finding.md`

Start with a TOML header, a title naming the consequence and a short
paragraph that explains why it matters. The paragraph appears in the
brief, so make it understandable on its own. It can wrap across lines.
Leave a blank line before the rest of the finding.

The [scheduled payment finding](findings/scheduled-payment/finding.md) opens like this.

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
- **Comparison** — Link the [stories](findings/scheduled-payment/cases.py)
  in your folder. Explain the observed result, what changes in the control
  or which mistake the nearest accepted check would miss.
- **Limit** — Identify the assumption or boundary that matters most.

Keep product questions and priorities in the conversation.

## Keep the evidence alongside the finding

Declare deterministic `case_*` [Casebook stories](../casebook/README.md)
in `cases.py`. Give each a unique ID within this finding, explicit dates
and recording times, and an assertion with `expect(...)` or an expected
rejection. Keep useful variations in declaration order.

For each central claim, identify the check that would fail if it stopped
being true. Check both sides of the comparison. For example, if Gia
receives the same $90 in two payments or three, check both the count
and the amount in each story.

```python
yield expect(
    group.has_payment_count(3, recipient=gia),
    group.has_payment_total(dollars(90), recipient=gia),
)
```

[Payment checks](../casebook/README.md#counting-recorded-payments) read
the ledger through the current step. Use `after=payment("deposit")` when
the claim covers only the remaining payments. Check an unpaid plan with
`group.suggests(...)`. A replay demonstrates one route. A claim that
every route needs that many payments also needs a proof or a search
with stated bounds.

Mark the decisive attempt in the example and control with exactly one
[`.focus_on(member)`](../casebook/README.md#focus-and-notes) per story.
Choose the action, reusable step or expected rejection in the scenario.
Casebook supplies the Circle and position. Other variations can omit the
focus. Use `.with_note(text)` to explain individual actions.

Use optional `notes.md` for deeper evidence. Append `## YYYY-MM-DD · Research · …`
for a boundary or `## YYYY-MM-DD · Review · …` for a useful comparison.
Keep notes factual. Omit decisions, transcripts and HTML.

Keep search scripts and raw output in Git-ignored `scratch/`. When a
search qualifies a finding, explain the result in `notes.md` so it makes
sense without the script. Describe the method, assumptions, tested range
and units, eligible count and stopping point. For a sample, include its
size and seed. Distinguish historical counts from checks in `cases.py`.
A negative result with no related finding belongs only in the chat digest.

## When evidence leaves the inbox

Follow [the review skill](../../.agents/skills/tabacus-review/SKILL.md).
Discuss the impact and obtain explicit permission before updating the
specification or removing research. Keep partly covered findings under
their existing names. Retire a folder only after the approved changes
pass verification. Repair links in guides, notes and examples.

Retiring a finding frees its name. Prefer a different name for unrelated
research so old references stay clear. Look up retired examples in the
accepted Casebook and Git history.

## Checks

To inspect work in place, use `checked = research.read_finding(folder).verify()`.
Verification runs the stories twice and keeps the first results in
`checked.runs`. Resolve `checked.blockers` before review.

- For a story error, look for the Casebook story ID and step in the
  message. If the second run broke, inspect the first run at that step.
- For inconsistent results, start with the first reported difference.
- If the verification code itself raises an unexpected exception, keep
  the evidence intact and report which check could not finish.

Call `checked = research.complete(folder)` when ready. It verifies the
current files, raises `ValueError` on blockers and leaves blocked work
under `WIP-`. Otherwise the folder loses the prefix. Refer to the finding
by `checked.finding.name` and use `checked.finding.path` for links.

Inspect `checked.for_review()` on the returned verification. It selects
reproducible failures or, if all stories pass, the example and optional
control. Keep failing assertions intact. Confirm the selected stories
demonstrate the claim.

After an approved review, inspect `research.verify_all()` for issues
across completed findings. It skips work in progress and continues past
broken stories. An unexpected error in a verification check interrupts
the scan. Research execution is separate from pytest.
