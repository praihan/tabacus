"""One return and one purchase, with a noncash credit on Maya's store account."""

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
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
crafts = circle("Crafts", members=(maya, jo))
start, later = day("2026-12-01"), day("2026-12-14")
morning = instant("2026-12-01 12:00Z")
checkout = instant("2026-12-14 12:00Z")
stall, shared = expense("stall"), expense("shared")
halves = equal_shares(maya, jo)
paid = expect(
    group.has_payment_count(1), group.has_payment_total(dollars(100), sender=jo, recipient=maya)
)
original = expect(
    stall.has_contributions({maya: dollars(100)}),
    stall.has_shares({jo: dollars(100)}),
)
reduced = expect(
    stall.has_contributions({maya: dollars(40)}),
    stall.has_shares({jo: dollars(40)}),
)
full = expect(
    shared.has_shares({maya: dollars(40), jo: dollars(40)}),
    jo.can_collect(dollars(20)),
    group.suggests(transfer(maya, jo, dollars(20))),
)


def settled() -> Steps:
    """Jo reimburses Maya for supplies that only Jo uses."""
    yield maya.pays_for(stall.id, dollars(100), on=start, split={jo: 1}).recorded_by(
        maya, at=morning
    )
    yield jo.pays(maya, dollars(100), on=start, id="stall-cost").recorded_by(jo, at=morning)
    yield original
    yield paid
    yield expect(group.everyone_is_settled(), group.suggests())


@scenario(id="crafts.return", start=crafts)
def case_return() -> Steps:
    """Count the store credit as a return to Maya and let her use it on the shared purchase."""
    yield from settled()
    yield (
        stall.correct_charge(dollars(40))
        .recorded_by(maya, at=instant("2026-12-08 12:00Z"))
        .with_note("A price edit stands in for the $60 store credit on Maya’s account.")
    )
    yield reduced
    yield paid
    yield expect(group.suggests(transfer(maya, jo, dollars(60))))
    yield (
        maya.pays_for(shared.id, dollars(80), on=later, split=halves)
        .recorded_by(maya, at=checkout)
        .focus_on(jo)
    )
    yield reduced
    yield expect(shared.has_contributions({maya: dollars(80)}))
    yield paid
    yield full


@scenario(id="crafts.discount", start=crafts)
def case_discount() -> Steps:
    """Use the $20 charged to Maya's card as the entire shared bill."""
    yield from settled()
    yield (
        maya.pays_for(shared.id, dollars(20), on=later, split=halves)
        .recorded_by(maya, at=checkout)
        .focus_on(jo)
    )
    yield original
    yield paid
    yield expect(
        shared.has_contributions({maya: dollars(20)}),
        shared.has_shares({maya: dollars(10), jo: dollars(10)}),
        jo.owes(dollars(10)),
        group.suggests(transfer(jo, maya, dollars(10))),
    )


@scenario(id="crafts.jo_funds", start=crafts)
def case_jo_funds() -> Steps:
    """Treat the credit as Jo's contribution when the store actually accepts it."""
    yield from settled()
    funding = {maya: dollars(20), jo: dollars(60)}
    yield (
        shared.charge(dollars(80), on=later, paid_by=funding, split=halves)
        .recorded_by(maya, at=checkout)
        .focus_on(jo)
    )
    yield original
    yield expect(shared.has_contributions(funding))
    yield paid
    yield full
