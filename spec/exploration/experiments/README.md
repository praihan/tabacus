# Reusable experiments

Some product questions can be understood through a single story. Others
require testing many combinations of amounts, members and payment orders.

Experiments let us systematically explore those combinations.

They help us discover counterexamples, identify boundaries and understand
how far an observation generalizes.

## From observation to experiment

Suppose we discover that paying part of a suggested transfer causes another
member's recipient to change.

A single story establishes that this can happen.

A systematic search can investigate which conditions produce the change,
whether additional transfers become necessary and whether an alternative
rule would avoid the problem.

```mermaid
flowchart TD
    accTitle: Testing an observation
    accDescr: Test a hypothesis within defined bounds. Replay an example in Casebook or record the limits of a search that found none.

    observe([Observation]) --> question[Form a hypothesis]
    question --> search[Run a bounded search]
    search -->|Example found| replay["Replay in<br/>Casebook"]
    search -->|None found| limits["Record scope<br/>and limits"]
    replay --> finding([Finding])
```

Prefer the smallest understandable story that demonstrates a discovery.

Keep the experiment when there is a concrete reason to rerun it.

## Understanding results

Every search has a defined scope.

For example, [`bank_outcomes 5 5`](bank_outcomes.py) finds that 480 out of
8,290 eligible payment instructions can cost an additional transfer while
bank payments are clearing.

That tells us something about the combinations we tested. It doesn't tell
us how frequently real households experience the problem.

Before drawing a conclusion, establish the following.

- Which inputs were eligible.
- Which amounts, group sizes and variations were tested.
- How many eligible examples were examined.
- Whether the search was exhaustive or sampled.
- Which assumptions were made about member behavior.

A search with no eligible examples is inconclusive.

A search with eligible examples and no counterexample establishes a useful
boundary within the tested scope.

## Running an experiment

Run from `spec/` using the project Python environment.

```console
uv run --locked python -m exploration.experiments.scheduled_grid 4 8 --debtors 2
```

Each module documents its assumptions and accepts `--help`.

Amounts use $10 units unless the experiment specifies otherwise.

Each completed search bound produces one JSON line.

| Field | Meaning |
| --- | --- |
| `search` | The experiment that ran |
| `status` | Whether the search produced a measurement |
| `bounds` | The inputs and limits of the search |
| `denominator` | Which measurement counts the eligible population |
| `measures` | The observed counts |
| `examples` | Concrete cases worth investigating |

For sampled searches, retain the seed so the investigation can be
reproduced.

## Types of experiments

### Payment stability

Investigate whether earlier payment instructions remain useful as the
group's balances change.

Examples include scheduled transfers, partial payments and combinations
of independently chosen payments.

See [scheduled payment searches](scheduled_grid.py).

### Workload and fairness

Investigate how the settlement algorithm distributes work between members.

A plan that minimizes the total number of payments may still ask one member
to make or reconcile considerably more transfers than another.

See [workload limits](workload_limits.py).

### Corrections and shared expenses

Investigate how changing an existing expense affects the group, including
members who had no involvement in the original purchase.

See [contribution changes](contribution_changes.py).

## Interpreting discoveries

Experiments can model member decisions and external events that Tabacus
cannot observe directly.

Confirm the resulting ledger behavior with Casebook before drawing a
product conclusion.

Record the important observation, its scope and its limitations in the
corresponding finding. Preserve large raw outputs locally.

See the [research record guide](../records.md) for the publication format.
