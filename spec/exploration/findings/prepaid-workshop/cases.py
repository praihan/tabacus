"""January workshop invoice paid in December. Both real payments have already happened."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    payment,
    scenario,
    transfer,
)

maya, jo, lee = member("Maya", id=1), member("Jo", id=2), member("Lee", id=3)
fees = named_split("workshop")
original, revised = fees.definition("pair"), fees.definition("three")
invoice, bank = expense("prepaid-class"), payment("first-half")
invoice_day = day("2027-01-05")
paid_day = day("2026-12-12")
halves = equal_shares(maya, jo)
thirds = equal_shares(maya, jo, lee)
agreed = original.starts_on(day("2026-12-01"), weights=halves).recorded_by(
    maya, at=instant("2026-12-01 10:00Z")
)
prepaid = maya.pays_for(invoice.id, dollars(900), on=invoice_day, split=fees).recorded_by(
    maya, at=instant("2026-12-12 10:00Z")
)
sent = jo.pays(maya, dollars(450), on=paid_day, id=bank.id).recorded_by(
    jo, at=instant("2026-12-12 10:30Z")
)
settled = expect(
    invoice.uses_definition(original),
    invoice.has_shares({maya: dollars(450), jo: dollars(450)}),
    group.everyone_is_settled(),
    group.suggests(),
)
receipt = expect(
    invoice.has_contributions({maya: dollars(900)}),
    bank.was_paid_on(paid_day),
    group.has_payment_count(1),
    group.has_payment_total(dollars(450), sender=jo, recipient=maya),
)
flat = circle("Flat", members=(maya, jo, lee))
saved = instant("2026-12-15 10:00Z")


def booking() -> Steps:
    """Check the initial $450 instruction and settlement before changing the terms."""
    yield agreed
    yield prepaid
    yield expect(group.suggests(transfer(jo, maya, dollars(450))))
    yield sent
    yield receipt
    yield settled


@scenario(id="workshop.first_day", start=flat)
def case_invoice_day() -> Steps:
    """On December 15 the January agreement already leaves Lee owing $150 to each roommate."""
    yield from booking()
    change = revised.starts_on(invoice_day, weights=thirds).recorded_by(lee, at=saved)
    yield change.focus_on(lee)
    yield expect(
        group.has_history(agreed, prepaid, sent, change),
        invoice.uses_definition(revised),
        invoice.has_shares({maya: dollars(300), jo: dollars(300), lee: dollars(300)}),
        maya.can_collect(dollars(150)),
        jo.can_collect(dollars(150)),
        lee.owes(dollars(300)),
        group.suggests(transfer(lee, maya, dollars(150)), transfer(lee, jo, dollars(150))),
    )
    yield receipt


@scenario(id="workshop.day_after", start=flat)
def case_next_day() -> Steps:
    """Starting the new terms one day later leaves all three settled."""
    yield from booking()
    change = revised.starts_on(day("2027-01-06"), weights=thirds).recorded_by(lee, at=saved)
    yield change.focus_on(lee)
    yield expect(group.has_history(agreed, prepaid, sent, change))
    yield settled
    yield receipt
