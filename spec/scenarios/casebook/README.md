# Casebook

Casebook describes Tabacus’s bill-splitting rules as stories you can read and run. A story starts with a group, describes what someone does, and checks the result.

```python
from scenarios.casebook import Steps, dollars, expect, scenario
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.partial_rent", start=september_rent_due)
def case_partial_payment() -> Steps:
    """Paying $250 toward $400 of rent leaves $150 due."""
    yield expect(jo).owes(dollars(400))

    yield jo.pays(maya, dollars(250), on="2026-09-29", id="part-rent").recorded_by(
        jo, at="2026-09-29T17:00:00Z"
    )

    yield expect(jo).owes(dollars(150))
```

The fixture supplies the rent bill. The opening check tells you what Jo owes, so you can follow the story without opening the fixture. Each `yield` is one step.

```mermaid
flowchart LR
    D["Declaration"]

    subgraph E["Execution"]
        direction TB
        Runner["Casebook runner"]
        Runner -->|"Attempts actions and reads group state"| Tabacus["Tabacus model"]
    end

    R["Reporting"]
    D -->|"Declared steps"| E
    E -->|"RunResult"| R
```

## Declaration

Declaration captures **what the author wants to try and what they expect to happen**. It describes the starting groups, actions, and checks as immutable data. A fixture is a reusable declaration of how a group reached its starting state.

Keeping this stage separate lets authors use the same vocabulary for actions they expect to succeed and actions they expect Tabacus to reject. Both are ordinary steps to declare. Deciding whether an action is valid belongs to execution.

## Execution

Execution determines **what actually happened**. The runner sets up each group, takes one step at a time, and selects the group that step belongs to. Only this stage calls Tabacus. Tabacus owns the financial rules and calculates the balances. The runner owns the order of the story and decides whether each outcome matches the declared expectation.

The runner records the outcome and the verdict separately. A rejected action can be a passing step when the story expected that rejection. At the first failed step, the runner stops. Its `RunResult` contains the steps that ran, what each observed, and the group snapshots before and after.

## Reporting

Reporting turns **a completed run into something a reader can understand**. Its input is the `RunResult`. A report can identify the group and step, show the expected and observed values, and use the surrounding snapshots to explain a change.

Keeping reporting separate means each presentation uses the facts from the same execution. Pytest can show a short failure trace. A visualizer could let someone move through the story one step at a time. Both can do their work from the recorded result alone.
