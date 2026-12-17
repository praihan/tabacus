# Casebook

Casebook is the framework used to describe, execute and inspect Tabacus
stories.

It supports two collections of stories.

- [Accepted scenarios](../scenarios/README.md) describe behavior we intend to preserve.
- [Exploration examples](../exploration/findings/) help us investigate behavior and discover new consequences.

Both use the same execution machinery.

## How it works

```mermaid
flowchart TD
    accTitle: How Casebook checks a story
    accDescr: The runner compares the story’s checks with observed outcomes. Pytest, the replay and research verification read the same result.

    story[Story] -->|Actions and checks| runner[Casebook runner]
    model[Reference model] -->|Observations| runner
    runner --> result([RunResult])
    result --> report([Pytest])
    result --> replay([Replay])
    result --> verification([Research verification])
```

Casebook separates three responsibilities.

| Stage | Responsibility |
| --- | --- |
| Declaration | Describe what to try and what to expect |
| Execution | Establish what actually happened |
| Reporting | Explain the recorded result |

## Declaration

A story describes a starting group, actions and expectations.

```python
yield expect(jo.owes(dollars(400)))

yield jo.pays(maya, dollars(250), on=day("2026-09-29"), id="part-rent").recorded_by(
    jo, at=instant("2026-09-29 17:00Z")
)

yield expect(jo.owes(dollars(150)), maya.can_collect(dollars(150)))
```

Each argument to `expect(...)` describes one fact about a member, expense,
payment or the selected group. The runner checks them in order against
the same snapshot. Each gets its own verdict and position in the trace.

A **fixture** describes a reusable starting history. Several scenarios can
share the same fixture and investigate different continuations.

The [scenario authoring guide](../scenarios/README.md) explains how to
construct complete stories.

### Counting recorded payments

Two stories can settle the same bill with different amounts of work.
Suppose Jo sends Maya $60 in a payment named `jo-to-maya` and Maya
returns it. Both balances end where they started. The Circle recorded
two payments totalling $120.

```python
yield expect(
    group.has_payment_count(2),
    group.has_payment_total(dollars(120)),
    group.has_payment_count(1, sender=jo, recipient=maya),
    group.has_payment_total(dollars(60), after=payment("jo-to-maya")),
)
```

Both checks include fixture payments in the selected Circle. Combine
`sender` and `recipient` to follow money in one direction. Use `after` to
exclude an earlier payment and everything accepted before it. The payment
date can differ from the order in which the Circle accepted the entries.
An unknown member or payment fails the check. No matches give zero.

Expenses and suggested transfers do not contribute to these totals.
Use `group.suggests(...)` to check the plan still on screen.

### Steps

Use `@step` to give one attempt and its checks a name. A step starts with
a recorded action, an expected rejection or another step. After that it
can yield any number of checks.

```python
from casebook import step


@step
def return_advance() -> Steps:
    yield maya.pays(leo, dollars(10), on=saturday, id="return").recorded_by(
        maya, at=instant("2026-12-12 14:00Z")
    )
    yield expect(payment("return").has_amount(dollars(10)))


@step
def return_advance_and_settle() -> Steps:
    yield return_advance()
    yield expect(group.everyone_is_settled())
```

Calling a step builds an immutable declaration. Yielding it in a scenario
runs the attempt once, followed by the inner checks and then the outer
checks. Here `yield return_advance_and_settle().focus_on(leo)` produces
one payment and two comparisons.

```mermaid
flowchart LR
    accTitle: How a composed step runs
    accDescr: Maya pays Leo once. Casebook checks the payment amount and then the balances. The replay opens on the payment.
    edit["Maya pays Leo $10"] --> amount["Check the payment amount"]
    amount --> balances["Check everyone is settled"]
    focus["Leo's replay"] -.-> edit
```

For several actions, use an ordinary generator and `yield from`. For
example, `yield from grocery_advance()` records the original bill and
Leo's payment. Each attempt can have its own checks and note.

### Focus and notes

Use `.focus_on(member)` to choose where the replay opens. Add an optional
`note=` there or use `.with_note(text)` on another attempt.

```python
yield ana_payment.with_note("Ana pays Cy while Bo's bank transfer is pending.")
yield bank_transfer().focus_on(cy, note="Cy has received $100 too much.")
yield expect(group.suggests(transfer(cy, dev, dollars(100))))
```

A scenario can have **at most one focus** across all Circles. Each attempt
can have one note. Annotations return a new declaration, so reusing the
original step in another story leaves it unmarked. A second focus or a
second note on the same attempt raises an error.

An expected rejection also counts as one attempt. Declare it separately
from checks on the preserved state.

```python
refusal = group.rejects(self_payment, because="A payment needs two distinct members.")
yield expect(refusal).focus_on(jo)
yield expect(jo.owes(dollars(400)))
```

Only an `AttemptResult` carries `focus_member` and `commentary`. These
annotations add no steps or edits. `result.focus` returns the marked
attempt, or `None` if the story has no focus or failed before it.

## Execution

The runner builds the initial group and processes the story one step at a
time.

For each action, it asks the reference model to apply the change. For each
expectation, it compares the expected result with the observed state.

Each entry in `result.steps` is one of two [recorded results](results.py).

- An `AttemptResult` records whether the Circle accepted or rejected an
  action. An ordinary action passes on acceptance. An expected rejection
  passes only when the reason matches exactly.
- A `CheckResult` compares an expected value with the observed value.
  Both `before` and `after` refer to the same snapshot.

| Outcome | Expectation | Verdict |
| --- | --- | --- |
| Payment accepted | Acceptance | Pass |
| Payment rejected | Rejection for the observed reason | Pass |
| Payment rejected | Acceptance | Fail |
| Balance is $150 | Balance should be $200 | Fail |

An expected rejection always preserves the ledger, even if the Circle
would have accepted the action. In that case the expectation fails.

Execution stops at the first failed step. The result preserves the steps
that ran and the information needed to explain the failure.

### Multiple groups

Use `Steps` when a story starts with a single Circle or fixture. If
`start` is a mapping, use `GroupedSteps` and select a key for every
declaration, even when the mapping contains only one Circle.

```python
from casebook import GroupedSteps, in_group, scenario


@scenario(id="groups.advance", start={"home": home_due, "studio": studio})
def case_return_home_advance() -> GroupedSteps:
    """Maya returns Leo's advance at Home. Studio stays settled."""
    home = in_group("home")
    yield home(expect(maya.owes(dollars(10))))
    yield home(return_advance_and_settle().focus_on(leo))
    yield in_group("studio")(expect(group.everyone_is_settled()))
```

Scope a reusable step at the call site. The same Circle applies to the
attempt and all its checks. The runner keeps separate snapshots for each
group, allowing a story to move between them.

### Inspecting a recorded moment

A `RunResult` lets you inspect the story without running it again.
Each Circle keeps its most recent snapshot, or its starting snapshot if
the runner made no attempts there. A snapshot's `payments` lookup follows
the order of accepted payments in its history.

| Question | Use |
| --- | --- |
| Where did each Circle start? | `result.initial` |
| Which actions did the runner try? | `result.attempts`, including fixture actions and rejections in execution order |
| What did the author mark? | `result.focus`, including its member, note and before/after snapshots |
| Where did **all** Circles stand immediately after that attempt? | `result.at_focus()` |
| Where did the story stop? | `result.final` |

In [the example of netting between Circles](../exploration/findings/net-between-circles/finding.md),
Jo pays Maya $20 at Home. At that moment Jo still owes $50 at Home and can
collect $50 at Studio. Later payments settle both Circles. Reading only
the final balances would hide the problem.

For a result with a focus, inspect the snapshots by Circle key.

```python
if result.focus is not None:
    for key, snapshot in result.at_focus().items():
        print(snapshot.name, snapshot.balances, result.final[key].balances)
```

A marked rejection leaves its Circle unchanged. If the story has no focus
or fails before reaching it, `result.focus` is `None` and `result.at_focus()`
raises `ValueError`.

## Reporting

Different consumers present those same facts in different ways.

- Pytest identifies which expectation failed.
- The viewer shows how a member's position changed.
- Research verification checks that a selected example has a focus and replays consistently.

Reporting should always use the recorded results. Financial calculations
belong to the reference model.

This separation allows us to improve the way a story is presented while
preserving the behavior it demonstrates.
