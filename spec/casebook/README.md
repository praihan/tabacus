# Casebook

Casebook is the framework used to describe, execute and inspect Tabacus
stories.

It supports two collections of stories.

- [Accepted scenarios](../scenarios/README.md) describe behavior we intend to preserve.
- [Exploration examples](../exploration/findings/) help us investigate behavior and discover new consequences.

Both use the same execution machinery.

## How it works

```mermaid
flowchart TD
    accTitle: How Casebook checks a story
    accDescr: The runner compares the story’s checks with observed outcomes. Pytest, the replay and the digest read the same result.

    story[Story] -->|Actions and checks| runner[Casebook runner]
    model[Reference model] -->|Observations| runner
    runner --> result([RunResult])
    result --> report([Pytest])
    result --> replay([Replay])
    result --> digest([Digest])
```

Casebook separates three responsibilities.

| Stage | Responsibility |
| --- | --- |
| Declaration | Describe what to try and what to expect |
| Execution | Establish what actually happened |
| Reporting | Explain the recorded result |

## Declaration

A story describes a starting group, actions and expectations.

```python
yield expect(jo).owes(dollars(400))

yield jo.pays(
    maya, dollars(250), on=day("2026-09-29"), id="part-rent"
).recorded_by(jo, at=instant("2026-09-29 17:00Z"))

yield expect(jo).owes(dollars(150))
```

The declaration describes the action and the expected result.

A **fixture** describes a reusable starting history. Several scenarios can
share the same fixture and investigate different continuations.

Declarations can also describe actions expected to fail, such as attempting
to record a payment of zero cents.

The [scenario authoring guide](../scenarios/README.md) explains how to
construct complete stories.

## Execution

The runner builds the initial group and processes the story one step at a
time.

For each action, it asks the reference model to apply the change. For each
expectation, it compares the expected result with the observed state.

The result records what happened and whether it matched the expectation.

| Outcome | Expectation | Verdict |
| --- | --- | --- |
| Payment accepted | Acceptance | Pass |
| Payment rejected | Rejection for the observed reason | Pass |
| Payment rejected | Acceptance | Fail |
| Balance is $150 | Balance should be $200 | Fail |

An expected rejection is a useful passing test. The group's ledger remains
unchanged.

Execution stops at the first failed step. The result preserves the steps
that ran and the information needed to explain the failure.

### Multiple groups

A story can involve several Circles. Each Circle has a local key and an
independent history.

```python
studio = in_group("studio")

yield studio(expect(maya).owes(dollars(30)))
```

The runner keeps separate snapshots for each group, allowing a story to
move between them.

## Reporting

The central output of execution is a `RunResult`.

It contains the starting state, executed steps, observations, verdicts
and resulting snapshots.

Different consumers present those same facts in different ways.

- Pytest identifies which expectation failed.
- The viewer shows how a member's position changed.
- The research digest summarizes the relevant evidence.

Reporting should always use the recorded results. Financial calculations
belong to the reference model.

This separation allows us to improve the way a story is presented while
preserving the behavior it demonstrates.
