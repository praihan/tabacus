# Casebook

Casebook expresses Tabacus rules as stories you can read from top to bottom and run with pytest. Each `yield` is one step. A recorded action advances the selected Circle to its next snapshot. An expectation checks the snapshot at that point in the story.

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

**Scenarios and fixtures.** `@scenario` gives a story its ID and starting point. The function’s docstring is its title. A fixture supplies reusable starting history. Here, the fixture supplies the rent bill, and the opening check shows that Jo owes $400.

**Actions and expectations.** `jo.pays(...)` describes a payment. Calling `.recorded_by(...)` supplies the recorder and recording time, producing a Tabacus `Edit`. Each run builds the starting snapshot and creates a fresh story iterator. The runner processes each step before requesting the next one, so the first balance check sees $400 and the second sees $150.

**Group scope.** A story that starts with one Circle applies every step to that Circle. For several Circles, give each one a key in the `start` mapping. With a `"home"` key, `home = in_group("home")` lets you write `yield home(expect(jo).is_settled())` to check Jo’s balance in Home’s latest snapshot.

## Where does a change belong?

| I want to… | Start in |
|---|---|
| Add a verb such as `jo.pays(...)` or a reference such as `expense(...)` | [Vocabulary](vocabulary.py), alongside the object the author uses |
| Add a check for an existing subject | Its expectation module for [members](expectations/members.py), [payments](expectations/payments.py), [expenses](expectations/expenses.py), or [groups](expectations/groups.py) |
| Teach `expect()` about a new subject | Its [typed overloads and dispatcher](expectations/__init__.py) |
| Change how monetary amounts are expressed | [Amounts](amounts.py) |
| Change how a scenario or fixture is declared | [Declarations](declarations.py) |
| Change what a story can yield or how a step selects its group | [Steps](steps.py) |
| Change how steps execute or failures identify their position | [Runner](runner.py) |

For the complete payment story and instructions on running it, see the [rent payment cases](../cases/payments/test_amounts.py) and the [spec guide](../../README.md).
