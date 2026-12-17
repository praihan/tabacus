# Casebook scenarios

The Casebook is a collection of stories that demonstrate how Tabacus
should behave.

Every accepted story is executable. If a change to the implementation
causes a story to fail, we can see precisely which expectation is no
longer being met.

## Reading a story

Consider Jo and Maya's rent.

Maya paid the landlord $1,000. Under their agreement, Maya covers 60%
and Jo covers 40%. Jo owes Maya $400.

Jo sends Maya $250.

What should Tabacus show?

```python
@scenario(id="payments.partial_rent", start=september_rent_due)
def case_partial_payment() -> Steps:
    """Paying $250 toward $400 of rent leaves $150 due."""

    yield expect(jo.owes(dollars(400)))

    yield jo.pays(maya, dollars(250), on=day("2026-09-29"), id="part-rent").recorded_by(
        jo, at=instant("2026-09-29 17:00Z")
    )

    yield expect(
        jo.owes(dollars(150)),
        maya.can_collect(dollars(150)),
        group.suggests(transfer(jo, maya, dollars(150))),
    )
```

Read the story from top to bottom. The first check establishes the debt.
Jo's payment changes the ledger. The final `expect(...)` checks three
consequences of that payment.

- Jo still owes $150.
- Maya can collect $150.
- Tabacus suggests that Jo pay Maya the remaining $150.

The [complete scenario](payments/test_amounts.py) includes the imports
and starting fixture.

When later payments would hide the moment that matters, you can
[choose where the replay opens](#choose-what-the-reader-sees).
The [rent corrections](splits/test_corrections.py) show how different
starting histories lead to the same review point.

To see the story interactively, ask Codex to replay it.

```text
$tabacus-visualize payments.partial_rent
```

## Exploring the Casebook

| Collection | What it demonstrates |
| --- | --- |
| [Groups](groups/) | Membership, independent Circles and history |
| [Expenses](expenses/) | Contributions, corrections and rounding |
| [Payments](payments/) | Partial payments, excess payments and rejections |
| [Splits](splits/) | Dated agreements and retroactive corrections |
| [Settlement](settlement/) | Suggested payments, tie-breaking and payment order |

## What belongs in the Casebook?

An accepted scenario should protect a specific product behavior that we
intend to preserve.

Good scenarios demonstrate one or more of the following.

- A common situation that members need to understand.
- A boundary where a small change produces a different outcome.
- A subtle rule that could easily be implemented incorrectly.
- A previously discovered failure mode.
- A deliberate design choice whose rationale might otherwise be forgotten.

Before adding a scenario, ask what plausible mistake it would catch.

If an existing scenario already catches that mistake, consider strengthening
or clarifying it.

## Accepted scenarios and research examples

Exploration uses the same storytelling framework.

| | Accepted scenario | Research example |
| --- | --- | --- |
| Purpose | Preserve intended behavior | Investigate a consequence |
| Meaning of a passing check | The implementation satisfies an accepted expectation | The investigation reproduced its stated observation |
| Lifetime | Maintained with the specification | Retained while the research remains useful |

A research example may become an accepted scenario after review.

A passing research example alone doesn't establish that the behavior is
desirable.

## Writing a scenario

### Choose one behavior

Give each scenario one clear purpose. Choose people and amounts that make
the relevant distinction easy to see.

A useful pair of scenarios might compare Bo paying $9 and $10 toward the
same $20 lunch bill. At $10, the settlement suggestions change because
two equally short plans become possible.

In the [settlement scenarios](settlement/test_plans.py), both stories
use `pay_toward_lunch()` to check that Ana still owes $10. Each story
checks its own suggested recipients.

### Give it a stable identity

Keep related stories together in `scenarios/<area>/test_<rule_family>.py`.

Use a module-level `case_*` generator with a unique `@scenario` ID.

```python
@scenario(id="payments.partial_rent", start=september_rent_due)
```

The ID allows tests, tools and conversations to refer to the story
consistently.

### Explain the choice

The first line of the docstring is the story's title. It should make sense
in a list of scenarios.

Use the following paragraphs to explain why the example matters,
particularly when another reasonable design could have produced a
different result.

### Make the starting situation visible

A shared fixture can establish the group's history.

Begin with an expectation that tells the reader what matters about that
history.

```python
yield expect(jo.owes(dollars(400)))
```

The reader should be able to follow the story without opening the fixture.

### Check the consequences

Place expectations immediately after the actions they explain.

Choose a check that would fail if the consequence changed. For a debt,
check the member’s balance. For a change of recipient, check the exact
suggestions. For the work involved in settling, check the
[number or total of recorded payments](../casebook/README.md#counting-recorded-payments).
Two routes can leave everyone settled while one requires an extra trip
to the bank.

### Reuse an action and its checks

In the [grocery stories](../exploration/findings/early-grocery-refund/cases.py),
Maya paid $60 and Jo paid $30 toward a $90 bill. Leo sent Maya $40,
which was $10 more than his share. Jo later corrects her contribution.

Every correction should update the contributions and preserve Leo's payment.
Use `@step` to keep those checks with the edit.

```python
from casebook import step


@step
def correct_bill(jo_paid: int) -> Steps:
    contributions = {maya: dollars(60), jo: dollars(jo_paid)}
    yield groceries.correct_charge(dollars(60 + jo_paid), paid_by=contributions).recorded_by(
        jo, at=instant("2026-12-13 10:00Z")
    )
    yield expect(
        groceries.has_contributions(contributions),
        advance.has_amount(dollars(40)),
    )
```

Leo's balance depends on whether Maya already sent him $10 back.
Check that consequence in each scenario.

### Choose what the reader sees

Use `.focus_on()` to choose the action and member a replay opens on.
Use `.with_note()` to explain another action. Here are two ways to
tell the grocery story with the same correction.

```python
# Maya keeps the advance.
yield from grocery_advance()
yield correct_bill(jo_paid=60).focus_on(leo, note="Leo's $40 now covers his entire share.")
yield expect(leo.is_settled())
```

```python
# Maya returns the advance before the correction.
yield from grocery_advance()
yield return_advance().with_note("Maya sends the extra $10 back on Saturday.")
yield expect(group.everyone_is_settled())
yield correct_bill(jo_paid=60).focus_on(leo, note="On Sunday, Leo owes $10 again.")
yield expect(
    leo.owes(dollars(10)),
    group.suggests(transfer(maya, jo, dollars(10)), transfer(leo, jo, dollars(10))),
)
```

Choose the perspective in the scenario. Other stories can reuse
`correct_bill()` with a different focus or leave it unmarked.

### Choose the simplest form

| What you need | What to write |
| --- | --- |
| Shared starting history | A fixture |
| One action | `yield action` |
| Checks at the same point in the story | `yield expect(...)` |
| The same checks in several places | `settled = expect(group.everyone_is_settled())`, then `yield settled` |
| One reusable attempt with checks | `@step`, then `yield correct_bill(...)` |
| Several actions in order | A generator, then `yield from grocery_advance()` |
| A story with its own ID and starting point | `@scenario` |

Keep straightforward actions inline. Extract a [step](../casebook/README.md#steps)
when its name helps readers follow the story or several stories share its checks.

### Keep it reproducible

Use explicit member IDs, calendar dates and recording instants.

Express monetary amounts with `dollars()` or `cents()`. Use plain integers
for weights and counts.

Distinguish the day money changed hands from the instant someone recorded it.

## Further reading

- [Casebook framework](../casebook/README.md) for declarations, execution and reporting.
- [Executable specification](../README.md) for running the catalog and development checks.
- [Exploration and review](../exploration/README.md) for investigating new situations.
