# Exploration and review

Exploration investigates member surprises, possible rule discrepancies
and gaps in Casebook coverage. Review is where you look at the evidence
together and decide whether to change the specification.

## Quick start

Open the Tabacus repository in Codex and choose a prompt.

| I want to… | Prompt |
| --- | --- |
| Let Codex choose what to investigate | `$tabacus-explore` |
| Investigate a specific question | `$tabacus-explore What happens when someone pays $2 more than they owe?` |
| Explore within a time budget | `$tabacus-explore for 8 hours on settlement suggestions` |
| Catch up on open product questions | `$tabacus-review` |
| Review a topic | `$tabacus-review What have we learned about changing payment suggestions?` |
| Review a finding and discuss a product choice | `$tabacus-review stale-payer-edit` |
| See the story and its limits on their own | `$tabacus-story stale-payer-edit` |
| Open a standalone replay | `$tabacus-visualize Show an accepted Casebook example of a partial payment` |

## Run, stop and resume

Run one explorer at a time per checkout. Without a topic, Codex uses
recent edits, the rules, existing findings and accepted scenarios to
choose what to test.

Codex saves verified findings as it goes. Search scripts and raw results
stay local in `scratch/`. The short digest links to findings, explains
what remains uncertain and suggests a review question when useful.
If a search turns up no counterexample, the digest says what was tested.

**You can stop at any time.** Unfinished findings stay in `WIP-` folders.
An existing finding under revision temporarily leaves review and returns
with the same name once verified.

To resume, give Codex the same topic.

```text
$tabacus-explore Continue exploring settlement suggestions
```

## Review the evidence

Choose a question from the review list, give a finding name such as
`scheduled-payment` or bring your own question. The reviewer compares what
the model did with the written rule and discusses what a member might
reasonably expect.

A reproducible failed check opens at the failure so you can compare the
expected and observed outcomes. If a story breaks or changes between
runs, the reviewer points to the affected step when available. If the
verification tool itself fails, the reviewer tells you what went unchecked.

For a passing finding, the [storyteller](../../.agents/skills/tabacus-story/SKILL.md)
walks through the events from a member's perspective. The assessment
weighs the consequences, how realistic the situation is and what the
evidence leaves open. The reviewer then discusses the choices in chat
and asks one question at a time.

**Inspect replay** opens the event behind a chapter. At a marked action,
read the **Casebook** notes and expand **AI interpretation**. When
**Compare with** appears, jump to the other case and back. **Return to
story** takes you back to the chapter you left, even after switching cases.
Use `$tabacus-visualize` to open the replay directly.

## Decide what to change

The reviewer summarizes the proposed changes, their impact on members
and any findings the changes would resolve. **Applying the proposal
requires your explicit approval.**

```mermaid
flowchart TD
    accTitle: From a finding to a decision
    accDescr: You can investigate further, defer or explicitly approve changes. Retire only covered findings after verification passes.

    explore[Explore] -->|Findings| review[Review together]
    review --> choice{Next step?}
    choice -->|Investigate| explore
    choice -->|Defer| keep([Keep open])
    choice -->|You approve edits| update["Update the spec<br/>and run checks"]
    update -->|Fail| keep
    update -->|Pass| retire([Retire covered findings])
```

A behavior change belongs in the written rules, reference model and
accepted scenarios. Correct behavior that surprises members can get a
note in the rules. A gap in coverage can be addressed by adding or
strengthening an accepted scenario.

Keep open questions and tentative answers in the conversation. Record
agreed decisions and their rationale in the specification. Retire only
findings that the approved changes fully address and that verification
confirms.

## Further reading

- [Writing a finding](writing-findings.md)
- [Python research tools](../tabacus_tools/README.md)
- [Accepted Casebook scenarios](../scenarios/README.md)
