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

## Run from this directory

The reference model uses Python 3.15 or later and the standard library. For development, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run the following commands from `spec/`. The first command creates a Python 3.15 environment and installs the local `tabacus` package, Ruff, and ty using `uv.lock`.

```console
uv sync --locked
uv run --locked python -m unittest discover -v
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked ty check
```

The regression tests exercise the rent scenario, rounding, and snapshot behavior. Ruff checks imports and type annotation coverage as well as its default lint rules. To apply the formatter, run `uv run ruff format .`. ty checks the annotated Python code. To run the tests with an existing Python 3.15+ installation, use `python -m unittest discover -v`.
