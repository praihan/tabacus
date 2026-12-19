"""A household uses money from two people to make a single bank transfer."""

from casebook import (
    Fixture,
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    group,
    instant,
    member,
    scenario,
    transfer,
)

jo, maya, sam = member("Jo", id=1), member("Maya", id=2), member("Sam", id=3)
saturday = day("2026-12-12")
home = Fixture(
    id="home.shopping",
    title="Sam pays for Jo's lamp. Maya buys groceries for all three roommates.",
    start=circle("Home", members=(jo, maya, sam)),
    steps=(
        sam.pays_for("lamp", dollars(30), on=saturday, split={jo: 1}).recorded_by(
            sam, at=instant("2026-12-12 09:00Z")
        ),
        maya.pays_for(
            "groceries", dollars(180), on=saturday, split=equal_shares(jo, maya, sam)
        ).recorded_by(maya, at=instant("2026-12-12 10:00Z")),
    ),
)
before = expect(
    jo.owes(dollars(90)),
    sam.owes(dollars(30)),
    maya.can_collect(dollars(120)),
    group.suggests(transfer(jo, maya, dollars(90)), transfer(sam, maya, dollars(30))),
    group.has_payment_count(0),
)


@scenario(id="joint.receipt", start=home)
def case_receipt() -> Steps:
    """Jo initiates the $120 transfer. Maya credits it all to the name on her receipt."""
    yield before
    receipt = jo.pays(maya, dollars(120), on=saturday, id="groceries").recorded_by(
        maya, at=instant("2026-12-12 12:00Z")
    )
    yield receipt.focus_on(sam)
    yield expect(
        group.has_history(*home.steps, receipt),
        group.has_payment_count(1),
        group.has_payment_total(dollars(120), recipient=maya),
        group.has_payment_total(dollars(120), sender=jo),
        group.has_payment_count(0, sender=sam),
        maya.is_settled(),
        jo.can_collect(dollars(30)),
        sam.owes(dollars(30)),
        group.suggests(transfer(sam, jo, dollars(30))),
    )


@scenario(id="joint.funding", start=home)
def case_funding() -> Steps:
    """Maya attributes $60 to each contributor in separate entries for the same receipt."""
    yield before
    half_jo = jo.pays(maya, dollars(60), on=saturday, id="groceries-jo").recorded_by(
        maya, at=instant("2026-12-12 12:00Z")
    )
    half_sam = sam.pays(maya, dollars(60), on=saturday, id="groceries-sam").recorded_by(
        maya, at=instant("2026-12-12 12:00Z")
    )
    yield half_jo
    yield half_sam.focus_on(sam)
    yield expect(
        group.has_history(*home.steps, half_jo, half_sam),
        group.has_payment_count(2),
        group.has_payment_total(dollars(120), recipient=maya),
        group.has_payment_total(dollars(60), sender=jo),
        group.has_payment_total(dollars(60), sender=sam),
        maya.is_settled(),
        jo.owes(dollars(30)),
        sam.can_collect(dollars(30)),
        group.suggests(transfer(jo, sam, dollars(30))),
    )


@scenario(id="joint.returned_savings", start=home)
def case_recipient_also_funds() -> Steps:
    """Maya receives $120 including $60 of her own money. She cannot pay herself the rest."""
    yield before
    time = instant("2026-12-12 12:00Z")
    part = jo.pays(maya, dollars(60), on=saturday, id="groceries-jo").recorded_by(maya, at=time)
    yield part
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        group.suggests(transfer(jo, maya, dollars(30)), transfer(sam, maya, dollars(30))),
    )
    savings = maya.pays(maya, dollars(60), on=saturday, id="groceries-maya").recorded_by(
        maya, at=time
    )
    yield savings.expect_rejection(because="A payment needs two distinct members.").focus_on(maya)
    yield expect(
        group.has_history(*home.steps, part),
        group.has_payment_count(1),
        group.has_payment_total(dollars(60)),
        group.has_payment_count(0, sender=maya),
        group.has_payment_total(dollars(60), recipient=maya),
        jo.owes(dollars(30)),
        sam.owes(dollars(30)),
        maya.can_collect(dollars(60)),
        group.suggests(transfer(jo, maya, dollars(30)), transfer(sam, maya, dollars(30))),
    )
