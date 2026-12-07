# Casebook

Casebook describes Tabacus’s rules for sharing expenses as stories you can read and run. A story starts with a group, describes what someone does, and checks the result.

```python
from casebook import Steps, day, dollars, expect, instant, scenario
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.partial_rent", start=september_rent_due)
def case_partial_payment() -> Steps:
    """Paying $250 toward $400 of rent leaves $150 due."""
    yield expect(jo).owes(dollars(400))

    yield jo.pays(maya, dollars(250), on=day("2026-09-29"), id="part-rent").recorded_by(
        jo, at=instant("2026-09-29 17:00Z")
    )

    yield expect(jo).owes(dollars(150))
```

The fixture supplies the rent expense. The opening check tells you what Jo owes, so you can follow the story without opening the fixture. Each `yield` is one step.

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

Declaration captures **what the author wants to try and what they expect to happen**. It describes the starting groups, actions, and checks as immutable data. Declarations use the IDs from `tabacus_rules.ids` to distinguish a named split from one dated definition of its terms. A fixture is a reusable declaration of how a group reached its starting state.

Declaration can check that a step is well formed and use shared Tabacus types to describe it. For example, an author can declare a payment of zero cents and say they expect a rejection. Building that step preserves the amount the author supplied. The financial decision belongs to execution.

## Execution

Execution determines **what actually happened**. Only this stage asks Tabacus to apply financial rules or calculate group state. The runner selects the group for each step and asks Tabacus to attempt the action or supply the facts for a check. Tabacus decides whether a payment is valid. The runner decides whether the outcome matches the author’s expectation.

The runner records the outcome and the verdict separately. A rejected action can be a passing step when the story expected that rejection. At the first failed step, the runner stops. Its `RunResult` contains the steps that ran, what each observed, and the group snapshots before and after.

## Reporting

Reporting explains **the result captured by execution**. Its input is a `RunResult`, with the observations, verdicts, and group snapshots for the steps that ran. A pytest trace can quote the recorded reason for rejecting the zero-cent payment. A visualizer can show the group’s balances before and after that step. Both read the same facts directly from the result.
