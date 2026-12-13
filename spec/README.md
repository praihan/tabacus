# Tabacus executable spec

Start with the [package guide](tabacus_rules/__init__.py). Each module gives a short overview. The classes and functions explain their rules with prose examples. For example, run `python -m pydoc tabacus_rules.DefineSplit` from this directory to read how a dated agreement sets each member's share of an expense.

| Chapter | Question |
|---|---|
| [Groups](tabacus_rules/groups.py) | Where does an entry count, and who recorded it? |
| [Splits](tabacus_rules/splits.py) | Which version of an agreement applies on the expense date? |
| [Expenses](tabacus_rules/expenses.py) | Who paid, who shared the expense, and who gets the extra cent? |
| [Payments](tabacus_rules/payments.py) | How much of a transfer counts toward this group? |
| [Balances](tabacus_rules/balances.py) | What does each member owe, and who should pay whom? |

Start a Circle with `Circle.create(name, members)`. It has its founding members and no ledger entries. Use `updated = circle.with_change(change, by=member, recorded_at=instant)` to get a new snapshot. Each accepted change adds one edit to its history.

## Casebook scenarios

The [Casebook framework guide](casebook/README.md) explains declaration, execution, and reporting.

Casebook is the behavioral spec for the implemented Circle rules. Maya and Jo's [60/40 September rent fixtures](scenarios/fixtures/september_rent_60_40.py) let a story begin when the agreement exists, when Jo owes $400, or when she has paid. For example, [paying part of the rent](scenarios/payments/test_amounts.py) starts with $400 due, and [correcting the split](scenarios/splits/test_corrections.py) starts after settlement.

| Catalog | What the stories cover |
|---|---|
| [Groups and history](scenarios/groups/) | Founding balances, separate Circles, membership, and acceptance order |
| [Payments](scenarios/payments/) | Partial, exact, and excess payments, who can record them, and rejected amounts |
| [Expenses and rounding](scenarios/expenses/) | Single and multiple payers, charge corrections, one-off shares, zero-cost expenses, and rounding |
| [Named splits](scenarios/splits/) | Expense dates, backdated entries, corrections, and rejected changes |
| [Settlement](scenarios/settlement/) | The fewest payments, the member-ID tie-break, and [paying in any order](scenarios/settlement/test_payment_order.py) |

To add a story, write a module-level `case_*` generator in a `test_*.py` file under `scenarios/`. Give `@scenario` a unique ID and a starting fixture. Use the first docstring line as the title and any following paragraphs as a description. The [scenario authoring guide](scenarios/README.md) covers naming, fixtures, and checks. Yield one action or `expect(subject)` assertion per step. Express money with `dollars(40)` or `cents(1)`. Share weights and edit counts use plain integers.

```python
from casebook import Steps, day, dollars, expect, group, instant, payment, scenario
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.recipient_records_rent", start=september_rent_due)
def case_recipient_records_rent() -> Steps:
    """Maya can record the rent payment she received from Jo."""
    yield expect(jo).owes(dollars(400))

    rent_payment = payment("jo-paid-september-rent")
    paid_on = day("2026-09-29")
    recorded_at = instant("2026-10-01 17:00Z")
    yield jo.pays(maya, dollars(400), on=paid_on, id=rent_payment.id).recorded_by(
        maya, at=recorded_at
    )

    yield expect(jo).is_settled()
    yield expect(maya).is_settled()
    yield expect(group).suggests()
    yield expect(rent_payment).was_paid_on(paid_on)
    yield expect(rent_payment).was_recorded_by(maya, at=recorded_at)
```

Pytest collects each scenario by its ID and reads its title from the declaration. Each execution builds the starting fixture, creates a fresh iterator, and processes each yielded step against the current snapshot before asking for the next. A failed expectation ends the story at that step. Shared fixtures are declarations that other fixtures and scenarios can use as starting points.

Use `expect(group)` for the active Circle's history, complete balances, or ordered suggestions. Use `expect(expense("september-rent"))` for the expense's shares and effective definition. For a [rejected entry](scenarios/payments/test_rejections.py), pass the recorded action directly to `expect(group).rejects(action, because=...)`. Casebook parses date and time literals as the story builds each step. Execution checks the financial and ledger rules.

A story that changes several Circles gives each starting Circle or fixture a local key. Use `in_group(key)(step)` for an action or expectation. When several steps use the same key, bind the helper once with `studio = in_group("studio")`. Then `yield studio(expect(maya).owes(dollars(30)))` checks Studio after its latest payment. Each run tracks the Circles independently and exposes immutable final snapshots under their original keys in `RunResult.final`. In the [Home and Studio story](scenarios/groups/test_opposite_debts.py), Maya pays $80 for electricity at Home and Jo pays $80 for paint in Studio. The story revisits Home after Maya records her Studio payment.

In the [parking story](scenarios/expenses/test_charge_corrections.py), Jo and Maya pay the merchant and Maya and Leo share the expense equally. Correcting the charge from $80 to $90 keeps the equal split. The correction takes effect once the payer amounts cover the full $90.

## Writing documentation

- Document every public type and function where it is defined. When a public alias or value needs explanation, put a short triple-quoted string immediately after its complete declaration.
- Put a short triple-quoted string immediately after a field declaration when its name and type leave a question about that field. Leave self-explanatory fields bare.
- Keep rules that connect fields in the class docstring. Mention a field there when it helps explain the rule.
- Start with what the caller can rely on. For a change, say when it takes effect and what it preserves. For a check, say exactly what passes and which group or snapshot it reads. One sentence is enough for a simple contract.
- Use the names people encounter in Tabacus. An **expense** records a shared cost. A **payment** records money transferred between members. Keep those terms consistent across code, docstrings, and scenarios.
- Add an example when it answers a question the prose leaves open. Use the smallest example that demonstrates the rule. Make runnable examples deterministic with explicit dates, IDs, and recording times wherever they matter.
- Keep multi-step stories in Casebook. A docstring should make sense to someone reading that type or function on its own.

## Type checking and validation

Rely on `ty` to check types. Use runtime checks for rules `ty` cannot enforce or when accepting untyped input.

## Run from this directory

The reference model uses Python 3.15 or later and the standard library. For development, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run the following commands from `spec/`. The first command installs the local package, pytest, Ruff, and ty using `uv.lock`.

```console
uv sync --locked
uv run --locked python -m pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked ty check
```

To run a suite or select a single story:

```console
uv run --locked python -m pytest tests/rules/
uv run --locked python -m pytest tests/casebook/
uv run --locked python -m pytest scenarios/
uv run --locked python -m pytest scenarios/ -k correct_settled_rent
uv run --locked python -m pytest scenarios/groups/test_opposite_debts.py::groups.opposite_debts_settle_separately
```

The first three commands run the rules API tests, Casebook framework tests, and behavioral catalog respectively. Use `--collect-only -q` to list the available cases.

See [Explore and review Tabacus](exploration/README.md) for the agent workflow and research records. See [Tabacus tools](tabacus_tools/README.md) for the Python helpers that check those records, run selected scenarios and render Casebook results.
