# Exploration and review

Exploration investigates member surprises, possible rule discrepancies
and gaps in Casebook coverage. Review is where you look at the evidence
together and decide whether to change the specification.

## Quick start

Open the Tabacus repository in Codex and choose a prompt.

| I want to… | Prompt |
| --- | --- |
| Explore the current research leads | `$tabacus-explore` |
| Investigate a specific question | `$tabacus-explore What happens when someone pays $2 more than they owe?` |
| Explore within a time budget | `$tabacus-explore for 8 hours on settlement suggestions` |
| Catch up on open product questions | `$tabacus-review` |
| Review a topic | `$tabacus-review What have we learned about changing payment suggestions?` |
| Open a standalone replay | `$tabacus-visualize Show an accepted Casebook example of a partial payment` |

## Run, stop and resume

Run one explorer at a time per checkout. Codex saves verified findings as
it goes. At the end, expect a short digest with finding names, what
remains uncertain and, when useful, a suggested question for review.
If nothing new turned up, the digest explains what was tested.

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

Passing stories open at the marked action. Read the **Casebook** notes
for context and expand **AI interpretation** to see how the result relates
to your question. When **Compare with** appears, use it to jump to the
corresponding action in the other story and back.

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

- [Research leads](research-leads.md)
- [Writing a finding](writing-findings.md)
- [Reusable experiments](experiments/README.md)
- [Python research tools](../tabacus_tools/README.md)
- [Accepted Casebook scenarios](../scenarios/README.md)
