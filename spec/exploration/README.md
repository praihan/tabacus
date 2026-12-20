# Exploration and review

Explore investigates what the current Tabacus rules mean for members.
Explain shows what happened and how much it matters. Review brings that
evidence into a discussion about whether anything should change.

## What belongs in the inbox

`findings/` is an inbox of actionable research. Keep evidence that could
prompt a product decision, an implementation fix or a new accepted check.

- **Member surprises** — Weigh the consequence against
  [expected usage and design priorities](../design/README.md#reading-the-specification).
- **Rule discrepancies** — Investigate ambiguities, contradictions and
  departures from the rules even in rare situations.
- **Casebook gaps** — Keep a gap only if an error that accepted scenarios
  miss could materially affect correctness or mislead members about their finances.

## Quick start

Open the Tabacus repository in Codex and choose a prompt.

| I want to… | Prompt |
| --- | --- |
| Let Codex choose what to investigate | `$tabacus-explore` |
| Investigate a specific question | `$tabacus-explore What happens when someone pays $2 more than they owe?` |
| Explore within a time budget | `$tabacus-explore for 8 hours on settlement suggestions` |
| See a finding's story and assessment | `$tabacus-explain <finding-name>` |
| Inspect a finding's ledger directly | `$tabacus-explain Replay <finding-name>` |
| Replay an accepted scenario | `$tabacus-explain Replay payments.partial_rent` |
| Catch up on open product questions | `$tabacus-review` |
| Review the inbox for cleanup | `$tabacus-review Which findings can we remove?` |
| Review a topic | `$tabacus-review What have we learned about changing payment suggestions?` |
| Discuss a particular finding | `$tabacus-review <finding-name>` |

Replace `<finding-name>` with a name from an exploration digest or the review list.

## Run, stop and resume

Run one explorer at a time per checkout. Codex investigates independently
and saves findings as it goes.

Each finding contains a written explanation and executable stories
demonstrating the consequence. Search scripts and raw results stay local
in `scratch/`.

The final digest highlights the most important discoveries, links to the
evidence and explains what remains uncertain.

**You can stop at any time.** Unfinished findings stay in `WIP-` folders.
An existing finding under revision temporarily leaves review until verified again.

To resume, give Codex the same topic.

```text
$tabacus-explore Continue exploring settlement suggestions
```

## Review the evidence

Use `$tabacus-explain` on its own or as part of a review. For a passing
finding, follow one member's story through the events that caused the
outcome. The assessment examines how realistic the situation is, who
could notice it and what recovery would take.

Use **Inspect replay** to examine an event and **Return to story** to
resume the same chapter. Ask for a replay to open the ledger directly.

A reproducible failed check opens directly at the discrepancy. If evidence
cannot be verified, the reviewer explains what remains unchecked.

Casebook commentary and AI interpretations are presented separately.

## Decide what to change

Start with `$tabacus-review` for a short list of outstanding questions
grouped by theme, or bring your own. The reviewer compares the evidence
with the [design documents](../design/README.md), accepted scenarios
and reasonable member expectations.

| Outcome | When | What happens |
| --- | --- | --- |
| Resolve | A verified change fully addresses the finding. | Remove it. |
| Dismiss | The evidence warrants no further action. | Remove it without claiming a fix. |
| Defer | The question still matters but can wait. | Keep it open. |

**Applying a change or removing a finding requires your explicit approval.**

```mermaid
flowchart TD
    accTitle: From a finding to a decision
    accDescr: Review can lead to more research, deferral, dismissal or a change. Verify the change before resolving the finding.

    explore[Explore] -->|Findings| review[Review together]
    review -->|Investigate further| explore
    review -->|Defer| keep([Keep open])
    review -->|Approve dismissal| remove([Remove finding])
    review -->|Approve change| update[Apply and verify]
    update --> verify{Fully addressed?}
    verify -->|No| keep
    verify -->|Yes, resolve| remove
```

Record approved decisions and their rationale in the relevant design
document. Open questions and tentative answers stay in conversation.

A principle or a decision about the member experience may need only a
documentation change. When a decision changes a modeled rule, update the
rule, reference model and accepted scenarios together.

## Further reading

- [Writing a finding](writing-findings.md)
- [Python research tools](../tabacus_tools/README.md)
- [Accepted scenarios](../scenarios/README.md)
