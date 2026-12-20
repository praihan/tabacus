"""Bo sends $1 to confirm a new recipient before sending larger amounts.

All transfers are entered promptly. The story supplies the confirmations.
Ana and Cy wait until Bo finishes, then follow the current suggestions.
"""

from casebook import (
    Steps,
    Transfer,
    cents,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    transfer,
)

people = tuple(
    member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Flo"), 1)
)
ana, bo, cy, dev, eli, flo = people
club = circle("Team shirts", members=people)
saturday = day("2026-10-10")
noon = instant("2026-10-10 12:00Z")
later = instant("2026-10-10 16:00Z")
one = dollars(1)
first_two = (transfer(ana, dev, dollars(69)), transfer(ana, flo, dollars(61)))
last_two = (transfer(cy, dev, dollars(29)), transfer(cy, eli, dollars(131)))
confirmed = first_two + last_two


def shirts() -> Steps:
    cards = {dev: dollars(98), eli: dollars(131), flo: dollars(161)}
    bill = expense("shirts")
    yield bill.charge(
        dollars(390), on=saturday, paid_by=cards, split={ana: 13, bo: 10, cy: 16}
    ).recorded_by(flo, at=noon)
    yield expect(
        bill.has_contributions(cards),
        bill.has_shares({ana: dollars(130), bo: dollars(100), cy: dollars(160)}),
        group.suggests(*first_two, transfer(bo, flo, dollars(100)), *last_two),
    )


def dollar_to_flo() -> Steps:
    yield from shirts()
    yield (
        bo.pays(flo, one, on=saturday, id="test-flo")
        .recorded_by(bo, at=instant("2026-10-10 13:00Z"))
        .focus_on(bo, note="Flo confirms the $1. Bo checks where to send the remaining $99.")
    )
    yield expect(
        bo.owes(dollars(99)),
        flo.can_collect(dollars(160)),
        group.suggests(
            transfer(ana, dev, dollars(98)),
            transfer(ana, eli, dollars(32)),
            transfer(bo, eli, dollars(99)),
            transfer(cy, flo, dollars(160)),
        ),
    )


def finish(plan: tuple[Transfer, ...], bo_count: int) -> Steps:
    for i, t in enumerate(plan):
        yield expect(group.suggests(*plan[i:]))
        yield t.sender.pays(t.recipient, t.amount, on=saturday, id=f"team-{i}").recorded_by(
            t.sender, at=later
        )
    yield expect(
        group.has_payment_count(6),
        group.has_payment_count(bo_count, sender=bo),
        group.has_payment_total(dollars(100), sender=bo),
        group.has_payment_total(dollars(390)),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="shirts.check_each", start=club)
def case_check_each() -> Steps:
    """Bo tests Flo, then Eli, then Dev before he can send the rest to Dev."""
    yield from dollar_to_flo()
    yield (
        bo.pays(eli, one, on=saturday, id="test-eli")
        .recorded_by(bo, at=instant("2026-10-10 13:10Z"))
        .with_note("Eli confirms the second test payment.")
    )
    ana_eli = transfer(ana, eli, dollars(130))
    cy_flo = transfer(cy, flo, dollars(160))
    yield expect(
        bo.owes(dollars(98)),
        eli.can_collect(dollars(130)),
        group.suggests(ana_eli, transfer(bo, dev, dollars(98)), cy_flo),
    )
    yield (
        bo.pays(dev, one, on=saturday, id="test-dev")
        .recorded_by(bo, at=instant("2026-10-10 13:20Z"))
        .with_note("Dev confirms the third test payment.")
    )
    yield expect(
        group.suggests(ana_eli, transfer(bo, dev, dollars(97)), cy_flo),
        bo.owes(dollars(97)),
        group.has_payment_count(3, sender=bo),
        group.has_payment_total(dollars(3), sender=bo),
    )
    yield bo.pays(dev, dollars(97), on=saturday, id="rest").recorded_by(bo, at=later)
    yield expect(
        bo.is_settled(),
        group.has_payment_total(one, sender=bo, recipient=flo),
        group.has_payment_total(one, sender=bo, recipient=eli),
        group.has_payment_total(dollars(98), sender=bo, recipient=dev),
    )
    yield from finish((ana_eli, cy_flo), 4)


@scenario(id="shirts.cent_less", start=club)
def case_cent_less() -> Steps:
    """A 99¢ test leaves Bo paying Flo $99.01. Everyone else keeps their instructions."""
    yield from shirts()
    yield (
        bo.pays(flo, cents(99), on=saturday, id="test-flo")
        .recorded_by(bo, at=instant("2026-10-10 13:00Z"))
        .focus_on(bo, note="Flo confirms 99 cents.")
    )
    yield expect(
        bo.owes(cents(9901)),
        flo.can_collect(cents(16001)),
        group.suggests(*first_two, transfer(bo, flo, cents(9901)), *last_two),
    )
    yield bo.pays(flo, cents(9901), on=saturday, id="rest").recorded_by(bo, at=later)
    yield expect(bo.is_settled(), group.has_payment_total(dollars(100), sender=bo, recipient=flo))
    yield from finish(confirmed, 2)


@scenario(id="shirts.keep_flo", start=club)
def case_keep_flo() -> Steps:
    """After sending $1, Bo sends the remaining $99 to Flo despite the change."""
    yield from dollar_to_flo()
    yield bo.pays(flo, dollars(99), on=saturday, id="rest").recorded_by(bo, at=later)
    yield expect(bo.is_settled(), group.has_payment_total(dollars(100), sender=bo, recipient=flo))
    yield from finish(confirmed, 2)
