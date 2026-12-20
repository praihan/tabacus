# Writing a finding

Check [what belongs in the inbox](README.md#what-belongs-in-the-inbox)
before writing a finding. Make the evidence self-contained.

Organize findings by consequence. Extend an existing finding when new
evidence explains the same outcome or establishes its limits. If two
consequences could warrant independent product decisions, give each its
own folder even when they arise from the same rule.

```text
<finding-name>/
├── finding.md    What happened and why it matters
├── cases.py      Stories that demonstrate the claim
└── notes.md      Optional reasoning and research limits
```

Choose a short, descriptive name beginning with a lowercase letter.
Use lowercase letters and digits separated by single hyphens. The `wip-`
prefix is reserved.

## finding.md

Start with a TOML header. The review brief displays the title and first
paragraph, so explain the consequence and why it matters immediately.

Suppose an investigation uncovered the recipient change demonstrated in
[Writing Casebook stories](../casebook/writing-stories.md).

The opening of the finding might look like this.

```markdown
+++
kind = "surprise"
example = "lunch.half"
control = "lunch.below_half"
+++

# Bo's lunch payment changes where Ana should send her $10

Ana's coffee debt stays the same. Paying one additional dollar toward
lunch changes which friend Tabacus suggests she pay.
```

Choose one `kind`.

| Kind | Use when |
| --- | --- |
| `surprise` | The observed outcome may conflict with a reasonable member expectation |
| `ambiguity` | Multiple plausible interpretations have different consequences |
| `contradiction` | Observed behavior appears to conflict with an established rule |
| `coverage` | An important consequence lacks an effective accepted check |

### Choose what reviewers see first

Set `example` to the local ID of the story that most clearly demonstrates
the consequence in the opening paragraph. An optional `control` names a
different story that helps explain it. Prefer a comparison that changes
one relevant fact.

In the lunch example, Bo pays $10 in one story and $9 in the other.
Ana owes $10 in both. Seeing the two plans together makes it clear that
Bo's extra dollar changes whom Ana should pay.

When extending a finding, reread the title and opening paragraph alongside
the selected stories. Would a reviewer who saw only these understand the
most important consequence? If the answer is no, update the title, summary
and story selection together. Keep useful variations in `cases.py` and
refer to them by story ID when explaining what they establish.

### Explain the evidence

Use these five headings in order by default. Omit any that don't apply.

- **Story** — What did the members do?
- **Expectation** — Who predicted what before replay? Credit the author
  or independent agent. Label hindsight explicitly.
- **Rule** — Link the relevant clause and explain what it implies.
- **Comparison** — Link `cases.py`. Explain what changed in the control
  or what an accepted check would miss.
- **Limit** — Which assumption or uncertainty matters most?

Keep observations, predictions and interpretations distinguishable.

## cases.py

Follow [Writing Casebook stories](../casebook/writing-stories.md).

Each story needs a distinct local ID, deterministic inputs and at least
one assertion or expected rejection.

For the example and optional control,
[mark the decisive attempt](../casebook/writing-stories.md#mark-the-moment-that-matters)
with `.focus_on(member)`.

Check every central claim on both sides of a comparison. If the finding
concerns a changed recipient, checking only the balance leaves the
consequence unprotected.

## notes.md

Append factual notes under `## YYYY-MM-DD · Research · …` or
`## YYYY-MM-DD · Review · …`.

Record useful investigation history, assumptions, counterexamples and limitations.

A replay demonstrates one route. Support broader claims with a proof or
limit them to the cases searched. Describe the method, range, units,
eligible count and stopping point. For samples, include the size and seed.

Make historical results understandable without the original search script.

Keep product questions, tentative decisions, transcripts and generated
HTML outside the finding.

## Completing a finding

Work through the [research API](../tabacus_tools/research.py) from `spec/`.

| Operation | Purpose |
| --- | --- |
| `research.start(name)` | Create or resume unfinished work |
| `research.reopen(name)` | Return a completed finding to work in progress |
| `research.complete(folder)` | Verify the evidence and make the finding available for review |

Authoring errors and inconsistent executions block completion. Diagnose
them in the working folder.

A reproducible failed expectation can be valuable evidence. Preserve the
failure and explain what it demonstrates.
