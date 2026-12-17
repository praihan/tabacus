# Exploration and review

Exploration helps us discover consequences of the Tabacus rules that we
may have overlooked.

Review is where we decide whether those consequences are desirable,
acceptable, confusing, or worth changing.

Both happen through conversation with Codex.

## Getting started

Open the Tabacus repository in Codex and choose a skill.

| Skill | Purpose |
| --- | --- |
| `$tabacus-explore` | Independently investigate the rules and discover new evidence |
| `$tabacus-review` | Understand outstanding product questions and work through them together |
| `$tabacus-visualize` | See an interactive replay of a particular story |

You can use any of these independently.

If you're returning after some time away, start with `$tabacus-review`.

## What are we looking for?

### Member surprises

Situations where an ordinary person might reasonably expect something
different from what Tabacus does.

For example, someone else makes a partial payment and suddenly the person
you're supposed to pay changes, even though you owe exactly the same amount.

### Rule inconsistencies and ambiguities

Situations where the written rules and implementation disagree, or where
different reasonable interpretations of a rule produce different outcomes.

### Missing Casebook coverage

Behavior that we intend to preserve but haven't adequately demonstrated
or tested.

A useful example should make a potential mistake visible.

## How the process works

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

### Explore independently

Give the explorer a specific question, a general area or a time budget.
Run one explorer at a time in each checkout.

```text
$tabacus-explore
```

```text
$tabacus-explore What happens when Jo overpays by $2?
```

```text
$tabacus-explore for 8 hours on settlement suggestions
```

The explorer works independently. It tests variations and saves each
useful discovery as soon as it can reproduce it. A discovery can add to
an existing finding or start a new one.

At the end, you get a short digest in chat with up to three discoveries,
what remains uncertain and a suggested question for review. If nothing
new turned up, you’ll see what was tested and where the search stopped.

**You can stop at any time.** The explorer keeps unfinished work in
folders starting with `WIP-`. New findings get a number once verified.
An existing finding under revision temporarily leaves review and returns
with the same number.

To resume, give the explorer the topic again.

```text
$tabacus-explore Continue exploring settlement suggestions
```

### When a check fails

The explorer runs each finding twice. If both runs fail the same
expectation, the disagreement is evidence you can review. If the runs
differ, the explorer reports the first difference and keeps the work
in `WIP-`. Ask it to continue that topic to investigate the cause.

### Review together

```text
$tabacus-review
```

The explorer and reviewer see the same short summary of every completed
finding. The reviewer groups related findings by theme and ranks the
outstanding questions by relevance to your topic and impact on members.

You can choose a question or introduce your own.

```text
$tabacus-review Why do suggested recipients keep changing?
```

The reviewer verifies each relevant finding, walks you through the
results and compares the implications of each choice. If the two runs
disagree or a story is incomplete, the reviewer explains what blocked
that finding. A reproducible failed check opens at the failure so you
can compare the expected and actual outcomes.

Passing stories open at the action the author marked. **Casebook** notes
explain individual actions. Expand **AI interpretation** at the review focus
to see how the result relates to your question. When a finding has a
control, use **Compare with** to jump to the corresponding moment in the
other story and back.

## Understanding the evidence

Keep five things distinct during a review.

| Term | Meaning |
| --- | --- |
| **Member expectation** | What someone might reasonably expect |
| **Observed behavior** | What the reference model actually did |
| **Intended behavior** | What the specification says should happen |
| **AI interpretation** | An explanation of the evidence and its possible implications |
| **Product decision** | What we have agreed Tabacus should do |

A predicted member expectation is a hypothesis. A surprising outcome can
be worth understanding even when every rule is working as intended.

## Making a decision

| Conclusion | Where the answer belongs |
| --- | --- |
| The behavior should change | Written rules, reference model and accepted scenarios |
| The behavior is correct but potentially confusing | A note or tip in the rules of engagement |
| The rationale is unclear | The relevant rule or scenario description |
| The behavior needs stronger protection | An accepted Casebook scenario |
| We need more evidence | Further exploration |
| We're undecided | Leave the research open |

**You control when changes are applied.**

The reviewer summarizes the proposed changes and their implications.
Applying those changes requires your explicit approval.

You can stop after the discussion and return to the subject later.

## An example decision

Ana owes Dev $10 for coffee. Bo owes Cy $20 for lunch.

Bo makes a partial payment.

| | Bo pays $9 | Bo pays $10 |
| --- | --- | --- |
| Ana owes | $10 | $10 |
| Bo owes | $11 | $10 |
| Ana's suggested recipient | Dev | Cy |
| Bo's suggested recipient | Cy | Dev |

The extra dollar changes both recipients. At $10, either pairing settles
the group in two payments, so member IDs break the tie.

We considered preserving the original recipients whenever both plans were
equally short. Doing so would make future suggestions depend on earlier
instructions.

We decided that identical balances and member IDs should produce identical
suggestions.

The existing implementation already did this. We
[documented the rationale](../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions),
called attention to the potential surprise, and added two
[Casebook scenarios](../scenarios/settlement/test_plans.py) to protect the
behavior.

## What stays behind?

Research is a means of improving the specification.

We retain useful findings and reproducible evidence while their implications
remain unresolved. Review questions are generated as needed, allowing us
to reconsider the evidence from different perspectives.

Once an answer has been incorporated and verified, the relevant research
can be retired.

**The lasting record of a product decision is the specification itself.**

## Further reading

- [Research leads](research-leads.md)
- [How findings are organized](writing-findings.md)
- [Reusable experiments](experiments/README.md)
- [Python research tools](../tabacus_tools/README.md)
