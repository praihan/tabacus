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

At $10, either pairing settles the Circle in two payments. Member IDs
break the tie.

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

The next four code blocks build on one another. Place them together in
a single Python file to run the example and control.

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
    transfer,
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
opening = expect(group.suggests(transfer(ana, dev, dollars(10)), transfer(bo, cy, dollars(20))))
```

## Record actions and check consequences

An action describes what happened. `recorded_by()` supplies the member
who entered it and when.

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
    yield pay_toward_lunch(dollars(10)).focus_on(ana, note="Bo pays half of his lunch bill.")
    yield expect(group.suggests(transfer(ana, cy, dollars(10)), transfer(bo, dev, dollars(10))))


@scenario(id="lunch.below_half", start=bills)
def case_below_half() -> Steps:
    """Bo pays $9 and Ana's suggested recipient stays Dev."""
    yield opening
    yield pay_toward_lunch(dollars(9)).focus_on(ana)
    yield expect(group.suggests(transfer(ana, dev, dollars(10)), transfer(bo, cy, dollars(11))))
```

Both stories check Ana's unchanged balance through `pay_toward_lunch()`.
Each then checks the complete suggested plan.

The [accepted settlement scenarios](../scenarios/settlement/test_plans.py)
demonstrate the same distinction.

## Choose the right expectation

Choose a check that would fail if the consequence you care about changed.

| Claim | Relevant check |
| --- | --- |
| Ana owes $10 | `ana.owes(dollars(10))` |
| Ana is settled | `ana.is_settled()` |
| Everyone is settled | `group.everyone_is_settled()` |
| Tabacus suggests particular transfers | `group.suggests(...)` |
| An expense was allocated correctly | `expense("coffee").has_shares(...)` |
| A recorded payment retained its amount | `payment("lunch-payment").has_amount(...)` |
| A member made a particular number of payments | `group.has_payment_count(...)` |
| A member sent a particular total | `group.has_payment_total(...)` |

Place expectations immediately after the actions they explain.

An `expect(...)` can contain multiple checks. Each receives its own
verdict against the same snapshot.

### Counting recorded payments

A balance tells you what remains outstanding. A payment history tells you
how much work members have already done.

Suppose someone sends $60 and the recipient returns it. Their balances
end where they started, but two payments moved a total of $120.

Use the following checks to distinguish these questions.

```python
yield expect(
    group.has_payment_count(2),  # Two recorded transfers.
    group.has_payment_total(dollars(120)),  # Gross amount moved.
)
```

Use `sender` and `recipient` to follow a particular member or direction.
Use `after` to measure activity following an earlier recorded payment.

For outstanding suggestions, use `group.suggests(...)`.

The [payment expectation docstrings](declaration/vocabulary.py) explain
filtering, acceptance order and boundary cases.

### Expected rejections

Call `.expect_rejection()` on a recorded action to check the exact reason
Tabacus refuses it.

```python
refusal = self_payment.expect_rejection(because="A payment needs two distinct members.")
yield refusal.expect(jo.owes(dollars(400)))
```

The runner checks Jo's balance only after a matching rejection. Use
`yield refusal` when the rejection itself is all you need to check.
The ledger stays unchanged even if the action unexpectedly succeeds
and the story fails.

See the [payment rejection scenarios](../scenarios/payments/test_rejections.py)
for complete examples.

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

Calling `.expect(...)` again appends checks and preserves any focus or note.
The runner executes the attempt once, then each check in order. The first
failure stops the story. To share checks between standalone and attached
uses, keep them in a tuple and use `expect(*checks)` or `action.expect(*checks)`.

See [actions](declaration/actions.py) and [standalone expectations and Circle
selection](declaration/steps.py) for the precise contracts.

## Mark the moment that matters

The ending of a story can hide its most interesting consequence.

Use `.focus_on(member)` to select the action and perspective where the
replay should open.

```python
yield pay_toward_lunch(dollars(10)).focus_on(ana)
```

Here Bo performs the action, but Ana experiences the surprising change.

A story may have one focus across all its Circles. The focus can carry a note.

```python
yield pay_toward_lunch(dollars(10)).focus_on(
    ana,
    note="Bo pays half of his lunch bill.",
)
```

Use `.with_note()` to explain another attempt without moving the focus.

Casebook notes belong to the authored story. Keep factual context and
enduring rationale there. AI interpretations can explain the significance
of an event during a particular review.

## Work with multiple Circles

Each Circle maintains its own history and balances.

Use `GroupedSteps` when the starting point is a mapping. Select a Circle
for every declaration with `in_group()`.

```python
from casebook import GroupedSteps, in_group


@scenario(id="lunch.independent", start={"home": bills, "studio": bills})
def case_independent() -> GroupedSteps:
    """Bo's payment at Home leaves Studio's suggestions unchanged."""
    home, studio = in_group("home"), in_group("studio")
    yield home(pay_toward_lunch(dollars(10)).with_note("Bo pays at Home."))
    yield studio(opening)
```

The action and its associated checks run in Home. Studio keeps its original
suggestions.

The group selection belongs at the call site, allowing a reusable step
to work in different Circles.

## Keep stories reproducible

- Supply explicit member IDs, dates and recording instants.
- Distinguish when money changed hands from when someone recorded it.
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
