# Exploration and review

Exploration investigates what the current Tabacus rules mean for members.
Review is where we examine the evidence together and decide whether
anything should change.

We look for three things.

- **Member surprises** — Outcomes someone might reasonably find unexpected.
- **Rule discrepancies** — Contradictions or ambiguities in the specification.
- **Casebook gaps** — Important behavior that our accepted scenarios leave unprotected.

## Quick start

Open the Tabacus repository in Codex and choose a prompt.

| I want to… | Prompt |
| --- | --- |
| Let Codex choose what to investigate | `$tabacus-explore` |
| Investigate a specific question | `$tabacus-explore What happens when someone pays $2 more than they owe?` |
| Explore within a time budget | `$tabacus-explore for 8 hours on settlement suggestions` |
| Catch up on open product questions | `$tabacus-review` |
| Review a topic | `$tabacus-review What have we learned about changing payment suggestions?` |
| Discuss a particular finding | `$tabacus-review <finding-name>` |
| See a finding's story and assessment | `$tabacus-story <finding-name>` |
| Inspect an accepted scenario | `$tabacus-visualize payments.partial_rent` |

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

Start with `$tabacus-review` for a curated list of outstanding product
questions, grouped by theme.

Choose a question or bring your own. The reviewer compares the observed
behavior with the written rules, accepted scenarios and reasonable member
expectations.

For a passing finding, you'll see a member story, its consequences and
the limits of the evidence. Use **Inspect replay** to examine the
underlying events and **Return to story** to continue.

A reproducible failed check opens directly at the discrepancy. If evidence
cannot be verified, the reviewer explains what remains unchecked.

Casebook commentary and AI interpretations are presented separately.

## Decide what to change

Discuss the implications and alternatives together. The reviewer summarizes
the proposed changes, their impact on members and the findings they would resolve.

**Applying a proposal requires your explicit approval.**

```mermaid
flowchart TD
    accTitle: From a finding to a decision
    accDescr: Explore a question, review the evidence, then investigate further, defer or approve a change. Verification precedes retirement.

    explore[Explore] -->|Findings| review[Review together]
    review --> choice{Next step?}
    choice -->|Investigate| explore
    choice -->|Defer| keep([Keep open])
    choice -->|Approve| update[Update the specification]
    update --> verify{Checks pass?}
    verify -->|No| keep
    verify -->|Yes| retire([Retire covered findings])
```

An approved outcome might involve a product rule change, an explanatory
note about surprising behavior, or an additional accepted scenario.

Open questions and tentative answers stay in conversation. Agreed decisions
and their rationale live in the specification.

A finding is retired only when the approved changes fully address it and
verification confirms the result.

## Further reading

- [Writing a finding](writing-findings.md)
- [Python research tools](../tabacus_tools/README.md)
- [Accepted scenarios](../scenarios/README.md)
