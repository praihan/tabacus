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

Casebook is the behavioral spec for the implemented Circle rules. Its [rent fixtures](scenarios/fixtures/rent.py) let a story begin when the agreement exists, when Jo owes $400, or when she has paid. For example, [paying part of the rent](scenarios/cases/payments/test_amounts.py) starts with $400 due, and [correcting the split](scenarios/cases/splits/test_corrections.py) starts after settlement.

| Catalog | What the stories cover |
|---|---|
| [Groups and history](scenarios/cases/groups/) | Founding balances, separate Circles, membership, and acceptance order |
| [Payments](scenarios/cases/payments/) | Partial, exact, and excess payments, who can record them, and rejected amounts |
| [Bills and rounding](scenarios/cases/expenses/) | Zero-cost bills, paying for others, fractional shares, and odd cents |
| [Named splits](scenarios/cases/splits/) | Bill dates, backdated entries, corrections, and rejected changes |
| [Settlement](scenarios/cases/settlement/) | The fewest payments and the member-ID tie-break |

To add a story, declare a module-level `case_*` value in a `test_*.py` file under `scenarios/cases/`. Give the `Scenario` a unique ID, a title, a starting fixture, and a tuple of steps. Record actions with an explicit recorder and instant. Put each assertion in an `expect(subject)` step at the point where it should hold. The runner builds the fixture and checks the steps against successive Circle snapshots. Pytest reports each scenario separately under its ID.

Use `expect(group)` for the active Circle's history, complete balances, or ordered suggestions. Use `expect(bill("september-rent"))` for the bill's shares and effective definition. To check group isolation, `expect(kitchen)` reads the specific Kitchen snapshot. For a [rejected entry](scenarios/cases/payments/test_rejections.py), pass a `lambda` to `expect(group).rejects(..., because=...)` so both field validation and recording happen at that step.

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
```

The first two commands run the model tests and Casebook framework tests, respectively. Use `--collect-only -q` to list the available cases.
