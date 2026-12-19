"""An added transfer cannot replace an entry recorded in the wrong direction."""

from casebook import (
    Fixture,
    Steps,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
saturday = day("2026-12-12")
desk = maya.pays_for("desk", dollars(80), on=saturday, split={jo: 1}).recorded_by(
    maya, at=instant("2026-12-12 09:00Z")
)
room = Fixture(
    id="room.desk",
    title="Maya bought an $80 desk entirely for Jo.",
    start=circle("Home", members=(maya, jo)),
    steps=(desk,),
)
at_ten = instant("2026-12-12 10:00Z")
mistake = maya.pays(jo, dollars(80), on=saturday, id="receipt").recorded_by(maya, at=at_ten)
correct = jo.pays(maya, dollars(80), on=saturday, id="receipt").recorded_by(
    jo, at=instant("2026-12-12 10:05Z")
)
new_entry = jo.pays(maya, dollars(80), on=saturday, id="another").recorded_by(
    jo, at=instant("2026-12-12 10:05Z")
)
wrong = expect(
    group.has_history(desk, mistake),
    group.has_payment_count(1),
    group.has_payment_total(dollars(80), sender=maya, recipient=jo),
    group.has_payment_count(0, sender=jo),
    jo.owes(dollars(160)),
    maya.can_collect(dollars(160)),
    group.suggests(transfer(jo, maya, dollars(160))),
)


@scenario(id="desk.try_again", start=room)
def case_try_again() -> Steps:
    """With the same ID the new transfer is rejected. With a fresh ID both entries count."""
    yield mistake.with_note("Only Jo sent money. Maya entered the parties backwards.")
    yield wrong
    yield correct.expect_rejection(because="Duplicate payment ID in this circle.")
    yield wrong
    yield new_entry.focus_on(jo, note="Jo tries a new entry for the same bank receipt.")
    yield expect(
        group.has_history(desk, mistake, new_entry),
        group.has_payment_count(2),
        group.has_payment_total(dollars(160)),
        group.has_payment_total(dollars(80), sender=jo, recipient=maya, after=payment("receipt")),
        group.has_payment_total(dollars(80), sender=maya, recipient=jo),
        jo.owes(dollars(80)),
        maya.can_collect(dollars(80)),
        group.suggests(transfer(jo, maya, dollars(80))),
    )


@scenario(id="desk.once", start=room)
def case_once() -> Steps:
    """With only Jo's actual payment recorded the desk is fully reimbursed."""
    yield correct.focus_on(jo)
    yield expect(
        group.has_history(desk, correct),
        group.has_payment_count(1),
        group.has_payment_total(dollars(80), sender=jo, recipient=maya),
        group.has_payment_count(0, sender=maya),
        group.everyone_is_settled(),
        group.suggests(),
    )
