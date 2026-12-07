# Tabacus executable spec

Start with the [package guide](tabacus/__init__.py). Each module gives a short overview. The classes and functions explain their rules with prose examples. For example, run `python -m pydoc tabacus.DefineSplit` from this directory to read how a dated agreement divides a bill.

| Chapter | Question |
|---|---|
| [Groups](tabacus/groups.py) | Where does an entry count, and who recorded it? |
| [Splits](tabacus/splits.py) | Which version of an agreement applies on the bill date? |
| [Expenses](tabacus/expenses.py) | Who paid, who shared the bill, and who gets the extra cent? |
| [Payments](tabacus/payments.py) | How much of a transfer counts toward this group? |
| [Balances](tabacus/balances.py) | What does each member owe, and who should pay whom? |

Start a Circle with `Circle.create(name, members)`. It has its founding members and no ledger entries. Use `updated = circle.with_change(change, by=member, recorded_at=instant)` to get a new snapshot. Each accepted change adds one edit to its history.

The [September rent correction scenario](rent_correction.py) follows a $1,000 bill and a $400 payment through a change to the original agreement. Jo pays on September 29 and records the payment on October 1. The payment date is a `CalendarDate`, and the caller supplies the recording time as an `Instant`. Call `rent_correction()` to obtain the settled and corrected snapshots, then pass either one to `tabacus.explore`.

## Casebook scenarios

The [Casebook framework guide](scenarios/casebook/README.md) explains steps, group scope, and where to add new actions or expectations.

Casebook is the behavioral spec for the implemented Circle rules. Maya and Jo's [60/40 September rent fixtures](scenarios/fixtures/september_rent_60_40.py) let a story begin when the agreement exists, when Jo owes $400, or when she has paid. For example, [paying part of the rent](scenarios/cases/payments/test_amounts.py) starts with $400 due, and [correcting the split](scenarios/cases/splits/test_corrections.py) starts after settlement.

| Catalog | What the stories cover |
|---|---|
| [Groups and history](scenarios/cases/groups/) | Founding balances, separate Circles, membership, and acceptance order |
| [Payments](scenarios/cases/payments/) | Partial, exact, and excess payments, who can record them, and rejected amounts |
| [Bills and rounding](scenarios/cases/expenses/) | Single and multiple payers, charge corrections, one-off shares, zero-cost bills, and rounding |
| [Named splits](scenarios/cases/splits/) | Bill dates, backdated entries, corrections, and rejected changes |
| [Settlement](scenarios/cases/settlement/) | The fewest payments and the member-ID tie-break |

To add a story, write a module-level `case_*` generator in a `test_*.py` file under `scenarios/cases/`. Give `@scenario` a unique ID and a starting fixture. Use the function docstring as the title. Yield one action or `expect(subject)` assertion per step. Express money with `dollars(40)` or `cents(1)`. Share weights and edit counts use plain integers.

```python
from scenarios.casebook import Steps, dollars, expect, group, payment, scenario
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.recipient_records_rent", start=september_rent_due)
def case_recipient_records_rent() -> Steps:
    """Maya can record the rent payment she received from Jo."""
    yield expect(jo).owes(dollars(400))

    rent_payment = payment("jo-paid-september-rent")
    yield jo.pays(maya, dollars(400), on="2026-09-29", id=rent_payment.id).recorded_by(
        maya, at="2026-10-01T17:00:00Z"
    )

    yield expect(jo).is_settled()
    yield expect(maya).is_settled()
    yield expect(group).suggests()
    yield expect(rent_payment).was_paid_on("2026-09-29")
    yield expect(rent_payment).was_recorded_by(maya, at="2026-10-01T17:00:00Z")
```

Pytest collects each scenario by its ID and reads its title from the declaration. Each execution builds the starting fixture, creates a fresh iterator, and processes each yielded step against the current snapshot before asking for the next. A failed expectation ends the story at that step. Shared fixtures are declarations that other fixtures and scenarios can use as starting points.

Use `expect(group)` for the active Circle's history, complete balances, or ordered suggestions. Use `expect(expense("september-rent"))` for the expense's shares and effective definition. For a [rejected entry](scenarios/cases/payments/test_rejections.py), pass the recorded action directly to `expect(group).rejects(action, because=...)`. Field and ledger validation both run when execution reaches the step.

A story that changes several Circles gives each starting Circle or fixture a local key. Use `in_group(key)(step)` for an action or expectation. When several steps use the same key, bind the helper once with `studio = in_group("studio")`. Then `yield studio(expect(maya).owes(dollars(30)))` checks Studio after its latest payment. Each run tracks the Circles independently and exposes immutable final snapshots under their original keys in `RunResult.final`. In the [Home and Studio story](scenarios/cases/groups/test_opposite_debts.py), Maya pays $80 for electricity at Home and Jo pays $80 for paint in Studio. The story revisits Home after Maya records her Studio payment.

In the [parking story](scenarios/cases/expenses/test_multiple_payers.py), Jo and Maya pay the merchant and Maya and Leo share the bill equally. Correcting the charge from $80 to $90 keeps the equal split. The correction takes effect once the payer amounts cover the full $90.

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
uv run --locked python -m pytest test_spec.py
uv run --locked python -m pytest tests/
uv run --locked python -m pytest scenarios/cases/
uv run --locked python -m pytest scenarios/cases/ -k correct_settled_rent
uv run --locked python -m pytest scenarios/cases/groups/test_opposite_debts.py::groups.opposite_debts_settle_separately
```

The first two commands run the model tests and Casebook framework tests, respectively. Use `--collect-only -q` to list the available cases.
