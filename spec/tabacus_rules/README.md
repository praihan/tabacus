# Tabacus reference model

`tabacus_rules` is the Python reference implementation of Tabacus's financial rules.

It helps us answer three questions about a group.

- How much of each expense should each member cover?
- How much does each member owe or have to collect?
- Which payments would settle the group?

The model currently supports Circles and implements a subset of the
[design specification](../design/README.md).

[Casebook](../casebook/README.md) uses the model to check
[accepted scenarios](../scenarios/README.md) and investigate the consequences
of product decisions.

## How it works

```mermaid
flowchart LR
    accTitle: How Tabacus calculates settlement
    accDescr: Expenses and split agreements determine each member's contributions and shares. These combine with recorded payments to determine balances, from which Tabacus suggests payments.

    expenses[Expenses] --> contributions[Contributions]
    expenses --> shares[Shares]
    splits[Split agreements] --> shares
    contributions --> balances[Balances]
    shares --> balances
    payments[Recorded payments] --> balances
    balances --> settlement[Suggested payments]
```

Each Circle keeps its own [ledger](../design/ledger.md) of expenses, payments
and named split definitions.

**The current ledger determines what members owe.** The model calculates shares,
balances and suggested payments from those entries whenever we explore the Circle.

The edit history preserves how the ledger came to be.

## What happens when something changes?

Suppose Maya records a $24 lunch shared equally with Jo. Jo pays Maya $12
and both are settled.

Later, Jo notices that lunch actually cost $16 and corrects the expense.

| | Before correction | After correction |
| --- | ---: | ---: |
| Lunch | $24 | $16 |
| Jo's share | $12 | $8 |
| Jo's recorded payment | $12 | $12 |
| Jo's balance | Settled | $4 to collect |

Jo's payment still counts. Maya now owes Jo $4.

The [accepted scenario](../scenarios/expenses/test_charge_corrections.py)
demonstrates this behavior.

Each accepted change produces a new **snapshot** of the Circle. Earlier
snapshots remain available to anyone holding them, so we can compare what
members owed before and after a change.

A rejected change leaves the Circle and its history intact.

## Using the model

Start with the [public API](__init__.py).

| Operation | Purpose |
| --- | --- |
| `Circle.create()` | Start a Circle with its founding members. |
| `circle.with_change()` | Apply a change and return the next snapshot. |
| `explore(circle)` | Calculate shares, balances and suggested payments. |

The caller supplies identifiers, dates and recording instants. The same
sequence of inputs produces the same results, making it possible to reproduce
and investigate a group's history.

## Finding the rules

| Module | Responsibility |
| --- | --- |
| [Groups](groups.py) | Circle membership, ledger entries, corrections and history |
| [Expenses](expenses.py) | Final costs, signed contributions and share allocation |
| [Splits](splits.py) | Participants, weights, dated agreements and recalculation limits |
| [Payments](payments.py) | Ordinary payments and debt forgiveness |
| [Tally](_tally.py) | Member balances from contributions, expense shares and payments |
| [Balances](balances.py) | Snapshot views and settlement plans |

The modules share common types for [identifiers](ids.py), [dates](dates.py),
[monetary amounts](_amounts.py) and [rule violations](_errors.py).

### Related design

Use relative Markdown links under *Related design* in the module docstring
to point to the design decisions that explain the implemented behavior.

Prefer specific sections and omit incidental dependencies.
Keep API contracts understandable independently of these references.

A reference does not imply that the model implements every behavior
described in the linked section.
