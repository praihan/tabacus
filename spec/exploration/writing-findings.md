# Writing a finding

Use one folder per consequence. Start its unique name with a lowercase
letter. Use lowercase letters and digits with single hyphens between
words. The `wip-` prefix is reserved.

```text
scheduled-payment/
├── finding.md    What happened and why it matters
├── cases.py      Stories that demonstrate the claim
└── notes.md      Optional reasoning and research limits
```

## finding.md

Start with a TOML header. The brief shows the title and first paragraph,
so name the consequence and explain why it matters. Leave a blank line
after the summary, as in [scheduled payment](findings/scheduled-payment/finding.md).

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

Choose one `kind` from `surprise`, `ambiguity`, `contradiction` or `coverage`.
Set `example` to a local story ID. An optional `control` names a different story.

Use these five headings in order by default. Omit any that don’t apply.

- **Story** — What did the members do?
- **Expectation** — Who predicted what before replay? Credit the author
  or independent agent. Label hindsight explicitly.
- **Rule** — Link the relevant clause and explain what it implies.
- **Comparison** — Link `cases.py`. Explain the outcome and what changes
  in the control or what an accepted check would miss.
- **Limit** — Which assumption or uncertainty matters most?

## cases.py

Give each `case_*` [Casebook story](../casebook/README.md#declaration) a distinct
local ID, fixed dates and recording times, and an assertion or expected
rejection. Use [`.focus_on(member)`](../casebook/README.md#focus-and-notes)
once in the example and once in any control, at the decisive attempt.

## notes.md

Append factual notes under `## YYYY-MM-DD · Research · …` or
`## YYYY-MM-DD · Review · …`. Leave product questions, decisions,
transcripts and HTML out of the finding.

A replay demonstrates one route. Support broader claims with a proof or
limit them to the cases searched. Describe the method, assumptions, range,
units, eligible count and stopping point. For samples, include size and
seed. Make historical results understandable without the script and
distinguish them from checks in `cases.py`.
