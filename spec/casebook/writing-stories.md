# Writing Casebook stories

A Casebook story describes a starting situation, something members do and
the consequences we expect to observe.

Use the same language for [accepted scenarios](../scenarios/README.md)
and [research examples](../exploration/writing-findings.md).

This guide develops a pair of stories that demonstrate how one person's
payment can change someone else's settlement suggestion.

## Start with the behavior

Suppose four friends share expenses.

- Dev paid $10 for Ana's coffee.
- Cy paid $20 for Bo's lunch.

Tabacus suggests that Ana pay Dev $10 and Bo pay Cy $20.

Bo sends Cy part of what he owes. What happens to Ana's suggestion?

| Bo pays | Ana still owes | Suggested recipient |
| --- | --- | --- |
| $9 | $10 | Dev |
| $10 | $10 | Cy |

When Bo pays $9, he still owes $11. Only the original pairing settles
everyone in two payments.

When Bo pays $10, Ana and Bo each owe exactly $10. Either pairing
settles everyone in two payments. In our example, Ana has the lower
sender ID and Cy has the lower recipient ID, so the
[tie-breaking rule](../design/settlement.md#ties) pairs Ana with Cy.

A check of Ana's balance alone would miss the change.

**Before writing a story, identify the plausible mistake it should catch.**

## Choose where the story belongs

| | Accepted scenario | Research example |
| --- | --- | --- |
| Location | `scenarios/<area>/test_<rule_family>.py` | `exploration/findings/<name>/cases.py` |
| Scenario ID | Unique across accepted scenarios | Unique within the finding |
| Purpose | Protect agreed behavior | Demonstrate an observation |
| Focus | Optional | Required for a passing example or control |

Use a module-level `case_*` generator decorated with `@scenario` and give
it a nonempty ID.

The first line of its docstring becomes the story title. Use subsequent
paragraphs to explain consequential or unintuitive choices.

The next four Python blocks build on one another. Place them together
in a single file to declare the example and control.

## Establish the starting history

Use a fixture when several stories share the same starting situation.

```python
from casebook import (
    ActionStep,
    Fixture,
    Money,
    Steps,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    scenario,
)

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
saturday = day("2026-10-10")

# Give both stories the same bills and member IDs.
bills = Fixture(
    id="lunch.bills",
    title="Dev paid for Ana's coffee and Cy paid for Bo's lunch.",
    start=circle("Club", members=(ana, bo, cy, dev)),
    steps=(
        dev.pays_for("coffee", dollars(10), on=saturday, split={ana: 1}).recorded_by(
            dev, at=instant("2026-10-10 09:00Z")
        ),
        cy.pays_for("lunch", dollars(20), on=saturday, split={bo: 1}).recorded_by(
            cy, at=instant("2026-10-10 12:00Z")
        ),
    ),
)
```

Each story receives its own execution of the fixture. Actions in one
story leave the other unchanged.

Make the important starting facts visible to someone reading the scenario.

```python
# Both stories start with the same suggested recipients.
opening = expect(
    group.suggests(
        ana.pay(dev, dollars(10)),
        bo.pay(cy, dollars(20)),
    )
)
```

## Record actions and check consequences

Use `bo.pay(cy, amount)` inside `group.suggests(...)` to check the settlement
plan. To record a payment, start with `bo.pays(cy, amount, on=..., id=...)`
and use `.recorded_by(...)` to say who entered it and when.

An expectation describes a fact that should hold at that moment.

Use `.expect(...)` to attach checks to an action. An ordinary function
can return the resulting `ActionStep` for several stories to reuse.

```python
def pay_toward_lunch(amount: Money) -> ActionStep:
    """Record Bo's payment and check the part of Ana's situation that stays the same."""
    payment = bo.pays(cy, amount, on=saturday, id="lunch-payment").recorded_by(
        bo, at=instant("2026-10-10 13:00Z")
    )
    return payment.expect(ana.owes(dollars(10)))
```

The payment amount varies. Ana's balance should remain unchanged in both stories.

The recipient depends on the amount, so each scenario checks that separately.

## Write the example and control

An example demonstrates the consequence. A control changes one relevant
fact to help explain it.

```python
@scenario(id="lunch.half", start=bills)
def case_half() -> Steps:
    """Bo pays $10 and Ana's suggested recipient changes to Cy.

    Either pairing settles the Circle in two payments. Member IDs break the tie.
    """
    yield opening
    yield pay_toward_lunch(dollars(10)).focus_on(ana, commentary="Bo pays half of his lunch bill.")
    yield expect(
        group.suggests(
            ana.pay(cy, dollars(10)),
            bo.pay(dev, dollars(10)),
        )
    )


@scenario(id="lunch.below_half", start=bills)
def case_below_half() -> Steps:
    """Bo pays $9 and Ana's suggested recipient stays Dev."""
    yield opening
    yield pay_toward_lunch(dollars(9)).focus_on(ana)
    yield expect(
        group.suggests(
            ana.pay(dev, dollars(10)),
            bo.pay(cy, dollars(11)),
        )
    )
```

Both stories check Ana's unchanged balance through `pay_toward_lunch()`.
Each then checks the complete suggested plan.

The [accepted settlement scenarios](../scenarios/settlement/test_plans.py)
demonstrate the same distinction.

## Inspect the result

Run the story and inspect the consequence from Ana's perspective.

```python
from casebook.execution import run
from casebook.reporting import render_failure, render_summary

result = run(case_half)
assert result.passed, render_failure(result)
print(render_summary(result))
```

The summary includes the following comparison at the marked focus.

```text
Before · Ana owes $10.00 · Suggested payments: Ana to Dev $10.00
After · Ana owes $10.00 · Suggested payments: Ana to Cy $10.00
```

Ana owes the same amount before and after Bo's payment. Her suggested
recipient changes.

Run `case_below_half` to inspect the control. Ana's suggested recipient
remains Dev.

Use `render_trace(result)` from `casebook.reporting` to inspect every
attempt and check. See [Inspecting a recorded moment](README.md#inspecting-a-recorded-moment)
for direct access to the recorded evidence.

## Choose the right expectation

Choose a check that would fail if the consequence you care about changed.

| Claim | Relevant check |
| --- | --- |
| Ana owes $10 | `ana.owes(dollars(10))` |
| Ana is settled | `ana.is_settled()` |
| Everyone is settled | `group.everyone_is_settled()` |
| Tabacus suggests Ana pay Dev $10 | `group.suggests(ana.pay(dev, dollars(10)))` |
| Tabacus suggests no payments | `group.suggests_no_payments()` |
| The edit history is empty | `group.has_empty_history()` |
| Coffee is dated Saturday | `expense("coffee").is_dated(saturday)` |
| Ana bears the entire cost of coffee | `expense("coffee").has_shares({ana: dollars(10)})` |
| Bo's payment applied $10 to the Circle | `payment("lunch-payment").has_applied_amount(dollars(10))` |
| The payment is dated Saturday | `payment("lunch-payment").is_dated(saturday)` |
| Bo's lunch payment is ordinary | `payment("lunch-payment").is_ordinary()` |
| The remainder was forgiven | `payment("remainder").records_forgiveness()` |
| A payment has no member note | `payment("lunch-payment").has_note(None)` |
| The coffee entry was deleted | `expense("coffee").is_deleted()` |
| Bo made one recorded payment | `group.has_payment_count(1, sender=bo)` |
| Bo's payments applied $10 in total | `group.payments_total(dollars(10), sender=bo)` |

Import `expense` and `payment` from `casebook` to refer to existing entries.

Supply at least one item to `group.has_history(...)` or `group.suggests(...)`.
Both check the complete sequence in order. For an empty sequence, use
`group.has_empty_history()` or `group.suggests_no_payments()`.

Place expectations immediately after the actions they explain.

An `expect(...)` can contain multiple checks. Each receives its own
verdict against the same snapshot.

### Correcting and deleting entries

Supply only the fields that change, then call `.recorded_by(...)` on the draft.

- Use `expense("coffee").correct(on=saturday)` to change the expense date.
  Supply `split=` in the same correction if the original split has no definition on Saturday.
- Use `dinner.correct(dollars(90))` for a cost change alone. Name the cost when
  correcting other fields too, as in `dinner.correct(final_cost=dollars(90), contributions=cards)`.
- Use `payment("lunch-payment").correct(dollars(9))` to change only the applied amount.
  Name it when correcting other fields too, as in
  `payment("lunch-payment").correct(applied_amount=dollars(9), note=None)`.
  This clears the member's note. Omitting `note` keeps it.
- Use `definition.correct(on=saturday)` to move a named split definition.
  Use `weights=equal_weights(ana, bo)` to give Ana and Bo equal weight, either
  on its own or with a new effective date.

Each reference also supports `.delete()`. Use `.is_deleted()` to verify that the
entry was deleted and `group.has_history(...)` to check who made each edit.

### Counting recorded payments

A balance tells you what remains outstanding. Payment counts and totals
describe the settlement activity already recorded.

Suppose one member pays another $60 and the recipient returns $60.
Both payments are applied in full. Their balances return to where
they started.

```python
yield expect(
    group.has_payment_count(2),  # Two recorded payments.
    group.payments_total(dollars(120)),  # Gross applied amount.
)
```

A payment's [applied amount](../design/payments.md#recording) is the
amount that counts toward the Circle's balances. For an ordinary payment,
the sender and recipient agree on this amount. If someone hands over $20
and only $18 counts, declare and check a payment of $18.

An agreement to [settle across Circles](../design/payments.md#settling-across-groups)
uses an ordinary `pays(...)` entry in each Circle. Use `note=` for a
member's explanation on the payment. Use `.with_commentary(...)` for the
story author's explanation of the attempt.

[Forgiveness](../design/payments.md#debt-forgiveness) counts toward payment
totals. Ana can forgive Bo 50¢ without Bo's agreement. Bo is the sender and
Ana is the recipient, whoever records it. Use the day Ana forgave the debt
for `on`. At recording time, the amount cannot exceed either Bo's debt or
Ana's available credit. Later corrections to an expense or split leave
the forgiven amount unchanged.

```python
yield ana.forgives(bo, cents(50), on=saturday, id="remainder").recorded_by(ana, at=noon)
yield expect(
    payment("remainder").records_forgiveness(),
    payment("remainder").has_applied_amount(cents(50)),
)
```

Counts and totals use current payments, including corrections and excluding deletions.
Use `recorded_after=payment("deposit")` to select only payments first recorded
after the deposit, regardless of their payment dates. Corrections preserve
the original recording order. Use `sender` and `recipient` to narrow the selection.

A valid selection with no payments totals zero. The check fails if a named
member is unknown or the boundary payment is missing or deleted.

For outstanding suggestions, use `group.suggests(...)`.

The [payment expectation docstrings](declaration/vocabulary.py) explain
filtering, acceptance order and boundary cases.

### Expected rejections

Call `.expect_rejection()` on a recorded action to check the exact
reason Tabacus refuses it.

Suppose Bo tries to record a payment to himself before paying Cy.

```python
@scenario(id="lunch.self_payment", start=bills)
def case_self_payment() -> Steps:
    """Bo cannot pay himself and still owes $20."""
    self_payment = bo.pays(bo, dollars(10), on=saturday, id="self").recorded_by(
        bo, at=instant("2026-10-10 13:00Z")
    )
    refusal = self_payment.expect_rejection(because="A payment needs two distinct members.")
    yield refusal.expect(bo.owes(dollars(20)))
```

The runner checks Bo's balance after the matching rejection. He still
owes the full $20.

Use `yield refusal` when the rejection itself is all you need to check.

If the rules unexpectedly accept the action, the trial fails and its
effects are discarded. The ledger stays unchanged.

See the [payment rejection scenarios](../scenarios/payments/test_rejections.py)
for more examples.

## Choose the simplest form

| What you need | What to write |
| --- | --- |
| A shared starting history | A fixture |
| One action | `yield action` |
| Checks at the same point | `yield expect(...)` |
| The same checks in several stories | Assign `expect(...)` to a name and yield it |
| One attempt with checks | `yield action.expect(...)` |
| An expected rejection | `yield action.expect_rejection(because=reason)` |
| One reusable attempt with checks | A function returning an `ActionStep` |
| Several actions in sequence | An ordinary generator and `yield from` |
| A story with its own ID and starting point | `@scenario` |

Keep straightforward actions inline.

Extract a step when its name helps readers understand the story or
several scenarios share the same checks.

Calling `.expect(...)` again appends checks and preserves any focus
or commentary. The runner executes the attempt once, then each check in order.

The first failure stops the story. A failed attached check leaves
the preceding committed action in the ledger.

To share checks between standalone and attached uses, keep them in
a tuple and use `expect(*checks)` or `action.expect(*checks)`.

See [actions](declaration/actions.py) and [standalone expectations and Circle
selection](declaration/steps.py) for the precise contracts.

## Mark the moment that matters

The ending of a story can hide its most interesting consequence.

Use `.focus_on(member)` to select the attempt and perspective where
a passing replay should open.

```python
yield pay_toward_lunch(dollars(10)).focus_on(ana)
```

Here Bo performs the action, but Ana experiences the surprising change.

A story may have one focus across all its Circles. Use `commentary=` to
explain what happens at that point.

```python
yield pay_toward_lunch(dollars(10)).focus_on(
    ana,
    commentary="Bo pays half of his lunch bill.",
)
```

Use `.with_commentary(...)` to explain an attempt without moving the focus.
Supply commentary only once per attempt. Calling `.focus_on(member)`
preserves existing commentary.

A failed execution opens at the discrepancy, even if it reached an
earlier focus.

Casebook commentary belongs to the authored story. Keep factual context and
enduring rationale there. AI interpretations can explain the significance
of an event during a particular review.

## Work with multiple Circles

Each Circle maintains its own history and balances.

Use `GroupedSteps` when the starting point is a mapping, even when
it contains only one key. Select a Circle for every declaration
with `in_group()`.

```python
from casebook import GroupedSteps, in_group


@scenario(id="lunch.independent", start={"home": bills, "studio": bills})
def case_independent() -> GroupedSteps:
    """Bo's payment at Home leaves Studio's suggestions unchanged."""
    home, studio = in_group("home"), in_group("studio")
    yield home(pay_toward_lunch(dollars(10)).with_commentary("Bo pays at Home."))
    yield studio(opening)
```

The action and its associated checks run in Home. Studio keeps its
original suggestions.

The group selection belongs at the call site, allowing a reusable step
to work in different Circles.

## Keep stories reproducible

- Supply explicit member IDs, dates and recording instants.
- Distinguish the date of a transfer, agreement or forgiveness from when someone recorded it.
- Express monetary amounts with `dollars()` or `cents()`. Use integers for weights and counts.
- Give each story one clear purpose and a stable identity.
- Record the reasoning behind consequential choices in the scenario description.
- Make each central claim independently checkable.

Run `just test` from `spec/` for accepted scenarios. Verify research
stories through their finding.

## Further reading

- [How Casebook works](README.md)
- [Accepted scenarios](../scenarios/README.md)
- [Writing a finding](../exploration/writing-findings.md)
- [Casebook declarations](declaration/)
- [Recorded results](results.py)
