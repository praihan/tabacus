# Casebook

Casebook describes, executes and checks stories about Tabacus.

- [Accepted scenarios](../scenarios/README.md) protect agreed behavior.
- [Research examples](../exploration/README.md) investigate consequences of the current rules.

Both use the same declaration language, reference model and recorded results.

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

A story begins with a Circle or a reusable starting history called a
**fixture**. A story can involve several independent Circles.

The author declares actions and expectations in order. An optional
**focus** identifies the attempt and member whose perspective best
illustrates the consequence.

The [runner](execution/runner.py) applies actions through a
[Circle adapter](execution/adapter.py) and records two kinds of results.

- An `AttemptResult` captures the Circle's response to an action and
  the state before and after.
- A `CheckResult` compares an expectation with a recorded observation.

Execution stops at the first failed verdict. The resulting
[`RunResult`](results.py) preserves every executed step, including
the failure.

Casebook validates each action immediately and keeps the immutable
Circle state at each step. The first check or reader to inspect that
state calculates its **snapshot**. Later readers share the same snapshot.
Reading the final balances skips intermediate snapshots while leaving
every earlier step available for inspection.

Import declaration helpers from [`casebook`](__init__.py).
[Writing Casebook stories](writing-stories.md) explains how to use them.

## Inspecting a recorded moment

Suppose Home and Studio each have a receipt named `paint`. Someone corrects
Home's receipt from $20 to $12. What happens to Studio's $50 receipt?

The [accepted scenario](../scenarios/groups/test_opposite_debts.py)
demonstrates that the two Circles remain independent.

```python
from casebook import expense
from casebook.execution import run
from casebook.reporting import render_failure, render_summary, render_trace
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint

result = run(case_two_receipts_named_paint)  # Execute the story once.
assert result.passed, render_failure(result)  # Explain any failed expectation.

print(render_summary(result))  # See each Circle's ending and any marked focus.
print(render_trace(result))  # Examine every attempted action and check.

original = result.recorded_step(expense("paint"), group="home")  # Find Home's original charge.
home = result.final["home"]  # Read Home's last snapshot.
studio = result.final["studio"]  # Read Studio's last snapshot.

print(original.after.expenses["paint"].cost.cents)  # 2000
print(home.expenses["paint"].cost.cents)  # 1200
print(studio.expenses["paint"].cost.cents)  # 5000
```

Each snapshot preserves the facts recorded at that moment. The correction
changes Home's current cost while the original receipt remains available
for inspection.

| Question | Where to look |
| --- | --- |
| Where did each Circle begin? | `result.initial` |
| What attempts and checks ran? | `result.steps` |
| Which actions were attempted? | `result.attempts` |
| Which moment did the author mark? | `result.focus` |
| Where did every Circle stand at that moment? | `result.at_focus()` |
| Where did each Circle finish? | `result.final` |

Reporting, research and visualization reuse the same `RunResult`
without executing the story again.

## Further reading

- [Writing Casebook stories](writing-stories.md)
- [Accepted scenarios](../scenarios/README.md)
- [Research and visualization](../tabacus_tools/README.md)
