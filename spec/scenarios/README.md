# Accepted scenarios

These executable stories demonstrate how Tabacus should behave.

Accepted scenarios and approved [design decisions](../design/README.md)
are equally authoritative for the behavior they cover. These stories make
the [rules in each topic](../design/README.md#reading-the-specification) concrete.

[Casebook](../casebook/README.md) runs each story against the Python
reference model and identifies the first expectation that fails.

## Rent

Suppose Maya pays $1,000 in rent. Under their agreement, Maya covers 60%
and Jo covers 40%.

Jo owes Maya $400. She sends Maya $250.

What should Tabacus show?

```python
from casebook import Steps, day, dollars, expect, group, instant, scenario, suggested_payment
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.partial_rent", start=september_rent_due)
def case_partial_payment() -> Steps:
    """Paying $250 toward $400 of rent leaves $150 due."""
    yield expect(jo.owes(dollars(400)))  # Establish Jo's starting debt.

    # Record the payment and who entered it.
    yield jo.pays(maya, dollars(250), on=day("2026-09-29"), id="part-rent").recorded_by(
        jo, at=instant("2026-09-29 17:00Z")
    )

    # Check both balances and the exact payment Tabacus suggests.
    yield expect(
        jo.owes(dollars(150)),
        maya.can_collect(dollars(150)),
        group.suggests(suggested_payment(jo, maya, dollars(150))),
    )
```

The story protects three related outcomes. Jo owes $150, Maya can collect
$150, and Tabacus suggests a payment between those two members.

See the [complete payment scenarios](payments/test_amounts.py), or ask
Codex to replay this one.

```text
$tabacus-explain Replay payments.partial_rent
```

## Exploring the collection

| Collection | What it demonstrates |
| --- | --- |
| [Groups](groups/) | Membership, independent Circles and history |
| [Expenses](expenses/) | Contributions, corrections and rounding |
| [Payments](payments/) | Partial payments, excess payments and rejections |
| [Splits](splits/) | Dated agreements and retroactive corrections |
| [Settlement](settlement/) | Suggested payments, tie-breaking and payment order |
| [Fixtures](fixtures/) | Reusable starting histories |

## What belongs here?

An accepted scenario should protect a specific behavior that matters to members.

Good scenarios capture everyday situations, meaningful boundaries,
deliberate design choices and previously discovered failure modes.

Before adding one, ask **what plausible mistake would this catch?**
Strengthen an existing scenario when it already covers the same behavior.

### Related design

Use relative Markdown links under *Related design* in the module docstring
to point to design decisions that explain the behavior the scenarios protect.

Prefer specific sections and omit incidental dependencies.
Keep the scenarios understandable independently of these references.

Omit references where the design documents do not yet describe the behavior.

### Accepted scenarios and research

Both use Casebook, but their expectations serve different purposes.

| | Accepted scenario | Research example |
| --- | --- | --- |
| Purpose | Preserve intended behavior | Investigate a consequence |
| A passing check means | The implementation satisfies an accepted expectation | The investigation reproduced an observation |
| Lifetime | Maintained with the specification | Retained while the evidence remains useful |

A research example may become an accepted scenario after review and an
explicit product decision.

## Further reading

- [Writing Casebook stories](../casebook/writing-stories.md)
- [How Casebook works](../casebook/README.md)
- [Development checks](../README.md#development)
- [Exploration and review](../exploration/README.md)
