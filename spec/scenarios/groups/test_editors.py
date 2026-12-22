"""A Circle member can record and correct a parking bill shared by two other members.

Related design

- [Who can edit the ledger](../../design/ledger.md#edits)
- [History](../../design/ledger.md#history)
- [Expense corrections](../../design/expenses.md#corrections)
- [Changes to named splits](../../design/splits.md#changes)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

lee = member("Lee", id=3)
house = circle("House", members=(maya, jo, lee))
pair = circle("House", members=(maya, jo))
sept = day("2026-09-01")
recorded = instant("2026-09-03 18:00Z")
parking = named_split("parking")
terms = parking.definition("september")
space = expense("space")
paid = payment("parking-money")
equal = terms.starts_on(sept, weights=equal_weights(maya, jo))
charge = maya.pays_for(space.id, dollars(400), on=sept, split=parking)
cash = jo.pays(maya, dollars(225), on=sept, id=paid.id)
price = space.correct(dollars(600)).recorded_by(lee, at=recorded)
usage = terms.correct(weights={maya: 5, jo: 3}).recorded_by(lee, at=recorded)


@scenario(id="groups.outsider_cannot_edit_parking", start=pair)
def case_outsider_cannot_edit_parking() -> Steps:
    """Lee is outside the Circle. Only Maya's entries appear in the parking history."""
    outside = "The editor must belong to the circle."
    drafts = (equal, charge, cash)
    entries = tuple(d.recorded_by(maya, at=recorded) for d in drafts)
    for draft, entry in zip(drafts, entries, strict=True):
        yield draft.recorded_by(lee, at=recorded).expect_rejection(because=outside)
        yield entry
    unchanged = expect(
        space.uses_definition(terms),
        space.has_contributions({maya: dollars(400)}),
        space.has_shares({maya: dollars(200), jo: dollars(200)}),
        paid.was_recorded_by(maya, at=recorded),
        group.has_payment_count(1),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        jo.can_collect(dollars(25)),
        group.suggests(suggested_payment(maya, jo, dollars(25))),
        group.has_history(*entries),
    )
    yield unchanged
    yield price.expect_rejection(because=outside)
    yield unchanged
    yield usage.expect_rejection(because=outside).focus_on(jo)
    yield unchanged


@scenario(id="groups.member_corrects_split_then_charge", start=house)
def case_member_corrects_split_then_charge() -> Steps:
    """Lee fixes the parking split first. The corrected price uses the new proportions.

    Lee records the parking bill and Jo's $225 payment without using the space.
    Jo uses it three days out of eight, and the actual rent is $600.
    """
    entries = tuple(d.recorded_by(lee, at=recorded) for d in (equal, charge, cash))
    yield from entries
    yield expect(
        space.has_contributions({maya: dollars(400)}),
        space.uses_definition(terms),
        space.has_shares({maya: dollars(200), jo: dollars(200)}),
        paid.was_recorded_by(lee, at=recorded),
        group.has_payment_count(1),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        group.suggests(suggested_payment(maya, jo, dollars(25))),
        group.has_history(*entries),
    )

    yield usage
    yield expect(
        space.has_shares({maya: dollars(250), jo: dollars(150)}),
        jo.can_collect(dollars(75)),
        lee.is_settled(),
        group.suggests(suggested_payment(maya, jo, dollars(75))),
    )

    yield price.focus_on(jo)
    yield expect(
        space.has_contributions({maya: dollars(600)}),
        space.uses_definition(terms),
        space.has_shares({maya: dollars(375), jo: dollars(225)}),
        group.has_payment_count(1),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        group.has_payment_count(0, sender=lee),
        group.has_payment_count(0, recipient=lee),
        group.everyone_is_settled(),
        group.suggests(),
        group.has_history(*entries, usage, price),
    )


@scenario(id="groups.payment_after_both_corrections", start=house)
def case_payment_after_both_corrections() -> Steps:
    """Jo's $200 and $25 settle the $225 share Lee has just corrected.

    Lee changes the charge from $400 to $600 and replaces halves with
    five days for Maya and three for Jo. Both changes must still apply
    when Jo records her second payment.
    """
    agreement = equal.recorded_by(maya, at=recorded)
    receipt = charge.recorded_by(maya, at=recorded)
    first = jo.pays(maya, dollars(200), on=sept, id=paid.id).recorded_by(maya, at=recorded)
    yield agreement
    yield receipt
    yield first
    yield expect(group.everyone_is_settled(), group.suggests())
    yield price
    yield expect(
        space.has_shares({maya: dollars(300), jo: dollars(300)}),
        jo.owes(dollars(100)),
        group.suggests(suggested_payment(jo, maya, dollars(100))),
    )
    yield usage
    current = (
        space.has_contributions({maya: dollars(600)}),
        space.uses_definition(terms),
        space.has_shares({maya: dollars(375), jo: dollars(225)}),
        paid.has_applied_amount(dollars(200)),
        lee.is_settled(),
    )
    yield expect(
        *current,
        jo.owes(dollars(25)),
        maya.can_collect(dollars(25)),
        group.suggests(suggested_payment(jo, maya, dollars(25))),
    )

    top_up = jo.pays(maya, dollars(25), on=day("2026-09-03"), id="top-up").recorded_by(
        jo, at=instant("2026-09-03 18:10Z")
    )
    yield top_up.focus_on(jo)
    yield expect(
        *current,
        group.has_history(agreement, receipt, first, price, usage, top_up),
        group.has_payment_count(2),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        group.everyone_is_settled(),
        group.suggests(),
    )
