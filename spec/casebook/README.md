# Casebook

Casebook is the framework for describing, executing and inspecting Tabacus
stories.

It supports two collections of stories.

- [Accepted scenarios](../scenarios/README.md) demonstrate behavior we intend to preserve.
- [Research examples](../exploration/README.md) investigate consequences of the current rules.

Both use the same language and execution machinery.

## How it works

```mermaid
flowchart TD
    accTitle: How Casebook checks a story
    accDescr: The runner compares declared expectations with observations from the reference model. Reporting, visualization and research consume the same recorded result.

    story[Story] -->|Actions and expectations| runner[Casebook runner]
    model[Reference model] -->|Observations| runner
    runner --> result([RunResult])
    result --> report[Pytest and reporting]
    result --> replay[Visualization]
    result --> research[Research verification]
```

| Component | Responsibility |
| --- | --- |
| [Declaration](declaration/) | Describe what to try and what to expect |
| [Execution](execution/) | Apply actions and check expectations |
| [Results](results.py) | Preserve what happened throughout the story |
| [Reporting](reporting/) | Explain the recorded outcomes |

## Declaring a story

A story begins with a Circle or a reusable starting history called a
**fixture**. It can also involve multiple independent Circles.

The author describes actions and expectations in order. A story may
mark one attempt as its **focus**, identifying the member and moment
that best illustrate its consequence.

Import story helpers and their types from [`casebook`](__init__.py).
[Writing Casebook stories](writing-stories.md) shows how to combine them.

## Executing a story

The [runner](execution/runner.py) asks the reference model to apply each
action through a [Circle adapter](execution/adapter.py). The adapter
translates declarations into model changes and exposes the resulting
state as a snapshot for Casebook to check.

Two kinds of results make up the execution history.

- An `AttemptResult` records an attempted action, its acceptance or
  rejection, and the state before and after.
- A `CheckResult` records an expected value and the corresponding observation.

Execution stops at the first failed expectation. The result preserves
everything that ran, including the failure.

## Inspecting a recorded moment

Suppose Home and Studio each have a receipt named `paint`. Someone corrects
Home's receipt from $20 to $12. What happens to Studio's $50 receipt?

The [accepted scenario](../scenarios/groups/test_opposite_debts.py)
demonstrates that the two Circles remain independent.

```python
from casebook import expense
from casebook.execution import run
from casebook.reporting import render_summary, render_trace
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint

result = run(case_two_receipts_named_paint)  # Execute the story once.
assert result.passed  # Check the verdict before interpreting the ending.

print(render_summary(result))  # See each Circle's ending and any marked focus.
print(render_trace(result))  # Examine every attempted action and check.

original = result.recorded_step(expense("paint"), group="home")  # Find Home's first charge.
home = result.final["home"]  # Read Home's last snapshot.
studio = result.final["studio"]  # Read Studio's last snapshot.

print(original.after.expenses["paint"].charge.cents)  # 2000
print(home.expenses["paint"].charge.cents)  # 1200
print(studio.expenses["paint"].charge.cents)  # 5000
```

The same `RunResult` also lets you inspect earlier moments.

| Question | Where to look |
| --- | --- |
| Where did each Circle begin? | `result.initial` |
| Which actions were attempted? | `result.attempts` |
| Which moment did the author mark? | `result.focus` |
| Where did every Circle stand at that moment? | `result.at_focus()` |
| Where did each Circle finish? | `result.final` |

Text reports make a run easy to inspect. Research and visualization
work directly with the same `RunResult`, preserving the original
attempts, snapshots and checks throughout.

## Further reading

- [Writing Casebook stories](writing-stories.md)
- [Accepted scenarios](../scenarios/README.md)
- [Research and visualization](../tabacus_tools/README.md)
