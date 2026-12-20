"""Each lunch involves different people from the purchase that follows."""

from casebook import (
    Money,
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

ana, bo, cy = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3)
dev, eli, flo = member("Dev", id=4), member("Eli", id=5), member("Flo", id=6)
gus, hal, ivy = member("Gus", id=7), member("Hal", id=8), member("Ivy", id=9)
club = circle("Club", members=(ana, bo, cy, dev, eli, flo, gus, hal, ivy))
lunch_day = day("2026-10-03")
tournament = day("2026-10-10")
half = cents(50)
last = payment("cy-lunch")
old_list = (transfer(bo, ana, half), transfer(cy, ana, half))
bo_to_hal = transfer(bo, hal, half)
cy_to_ivy = transfer(cy, ivy, half)
flo_to_ana = transfer(flo, ana, dollars(1))


def lunch(amount: Money) -> Steps:
    yield ana.pays_for(
        "lunch", cents(3150), on=lunch_day, split=equal_shares(ana, bo, cy)
    ).recorded_by(ana, at=instant("2026-10-03 13:00Z"))
    yield expect(expense("lunch").has_shares(dict.fromkeys((ana, bo, cy), cents(1050))))
    yield bo.pays(ana, amount, on=lunch_day, id="bo-lunch").recorded_by(
        bo, at=instant("2026-10-03 13:15Z")
    )
    yield cy.pays(ana, amount, on=lunch_day, id=last.id).recorded_by(
        cy, at=instant("2026-10-03 13:16Z")
    )
    yield expect(
        group.has_payment_count(2),
        group.has_payment_total(amount, sender=bo, recipient=ana),
        group.has_payment_total(amount, sender=cy, recipient=ana),
    )


def supplies() -> Steps:
    """Three volunteers buy supplies for teams of four, five and six."""
    sizes = {dev: 4, eli: 5, flo: 6}
    yield gus.pays_for("drinks", dollars(59), on=tournament, split=sizes).recorded_by(
        gus, at=instant("2026-10-10 09:00Z")
    )
    yield hal.pays_for("snacks", cents(5050), on=tournament, split=sizes).recorded_by(
        hal, at=instant("2026-10-10 09:15Z")
    )
    yield (
        ivy.pays_for("badges", cents(4050), on=tournament, split=sizes)
        .recorded_by(ivy, at=instant("2026-10-10 09:30Z"))
        .focus_on(dev, note="All the tournament bills are now in.")
    )
    yield expect(
        dev.owes(dollars(40)),
        eli.owes(dollars(50)),
        flo.owes(dollars(60)),
        gus.can_collect(dollars(59)),
        hal.can_collect(cents(5050)),
        ivy.can_collect(cents(4050)),
        group.has_payment_count(0, after=last),
    )


@scenario(id="club.waived", start=club)
def case_waived() -> Steps:
    """Ana forgives the last dollar. Bo and Cy each get a new person to pay."""
    yield from lunch(dollars(10))
    yield expect(
        ana.can_collect(dollars(1)), bo.owes(half), cy.owes(half), group.suggests(*old_list)
    )
    yield from supplies()
    yield expect(
        group.suggests(
            bo_to_hal,
            cy_to_ivy,
            transfer(dev, ivy, dollars(40)),
            transfer(eli, hal, dollars(50)),
            flo_to_ana,
            transfer(flo, gus, dollars(59)),
        )
    )
    yield dev.pays(ivy, dollars(40), on=tournament, id="dev").recorded_by(
        dev, at=instant("2026-10-10 10:00Z")
    )
    yield eli.pays(hal, dollars(50), on=tournament, id="eli").recorded_by(
        eli, at=instant("2026-10-10 10:10Z")
    )
    yield flo.pays(gus, dollars(59), on=tournament, id="flo").recorded_by(
        flo, at=instant("2026-10-10 10:20Z")
    )
    yield expect(
        group.has_payment_count(3, after=last),
        group.has_payment_total(dollars(149), after=last),
        group.suggests(bo_to_hal, cy_to_ivy, flo_to_ana),
        flo.owes(dollars(1)),
        ana.can_collect(dollars(1)),
        hal.can_collect(half),
        ivy.can_collect(half),
    )

    yield (
        flo.pays(hal, half, on=tournament, id="hal")
        .recorded_by(flo, at=instant("2026-10-10 10:30Z"))
        .with_note("The teams agree to cover the last dollar without involving the lunch group.")
    )
    yield expect(group.suggests(*old_list, transfer(flo, ivy, half)))
    yield flo.pays(ivy, half, on=tournament, id="ivy").recorded_by(
        flo, at=instant("2026-10-10 10:35Z")
    )
    yield expect(
        group.has_payment_count(5, after=last),
        group.has_payment_total(dollars(150), after=last),
        group.has_payment_total(dollars(60), sender=flo),
        group.suggests(*old_list),
        *(person.is_settled() for person in (dev, eli, flo, gus, hal, ivy)),
    )


@scenario(id="club.paid", start=club)
def case_paid() -> Steps:
    """Bo and Cy pay $10.50 at lunch. Every team pays different volunteers."""
    yield from lunch(cents(1050))
    yield expect(group.everyone_is_settled(), group.suggests())
    yield from supplies()
    plan = (
        transfer(dev, gus, dollars(9)),
        transfer(dev, hal, dollars(31)),
        transfer(eli, gus, dollars(50)),
        transfer(flo, hal, cents(1950)),
        transfer(flo, ivy, cents(4050)),
    )
    yield expect(
        ana.is_settled(),
        bo.is_settled(),
        cy.is_settled(),
        group.suggests(*plan),
    )
    for i, row in enumerate(plan):
        yield row.sender.pays(row.recipient, row.amount, on=tournament, id=f"team-{i}").recorded_by(
            row.sender, at=instant(f"2026-10-10 10:0{i}Z")
        )
    yield expect(
        group.has_payment_count(5, after=last),
        group.has_payment_total(dollars(150), after=last),
        group.everyone_is_settled(),
        group.suggests(),
    )


penny = cents(1)
order = expense("equipment")
card_amounts = {eli: cents(1401), flo: dollars(22), gus: cents(799)}
small_club = circle("Climbing club", members=(ana, bo, cy, dev, eli, flo, gus, hal))
old_penny = transfer(ana, hal, penny)
new_card_payments = (
    transfer(bo, flo, dollars(22)),
    transfer(cy, gus, cents(799)),
    transfer(dev, eli, dollars(14)),
)


def open_penny() -> Steps:
    yield hal.pays_for("lunch", cents(2001), on=lunch_day, split={ana: 1}).recorded_by(
        hal, at=instant("2026-10-03 12:00Z")
    )
    yield (
        ana.pays(hal, dollars(20), on=lunch_day, id="cash")
        .recorded_by(ana, at=instant("2026-10-03 12:05Z"))
        .with_note("Hal tells Ana to forget the penny.")
    )
    yield expect(
        group.suggests(old_penny), group.has_payment_count(1), group.has_payment_total(dollars(20))
    )
    yield order.charge(
        dollars(44), on=tournament, paid_by=card_amounts, split={bo: 11, cy: 4, dev: 7}
    ).recorded_by(flo, at=instant("2026-10-10 10:00Z"))
    yield expect(
        order.has_shares({bo: dollars(22), cy: dollars(8), dev: dollars(14)}),
        order.has_contributions(card_amounts),
        group.suggests(
            transfer(ana, eli, penny),
            *new_card_payments[:2],
            transfer(cy, hal, penny),
            new_card_payments[2],
        ),
    )


@scenario(id="climbing.ana_pays", start=small_club)
def case_ana_pays() -> Steps:
    """Ana pays Hal the penny. All three buyers get different recipients."""
    yield from open_penny()
    yield (
        ana.pays(hal, penny, on=tournament, id="penny")
        .recorded_by(ana, at=instant("2026-10-10 10:05Z"))
        .focus_on(bo)
    )
    yield expect(
        group.has_payment_count(1, after=payment("cash")),
        group.has_payment_total(penny, after=payment("cash")),
        ana.is_settled(),
        hal.is_settled(),
        bo.owes(dollars(22)),
        group.suggests(
            transfer(bo, eli, cents(1401)),
            transfer(bo, gus, cents(799)),
            transfer(cy, flo, dollars(8)),
            transfer(dev, flo, dollars(14)),
        ),
    )


@scenario(id="climbing.cy_pays", start=small_club)
def case_cy_pays() -> Steps:
    """Cy sends the penny directly to Eli. The three larger payments stay in place."""
    yield from open_penny()
    yield (
        cy.pays(eli, penny, on=tournament, id="penny")
        .recorded_by(cy, at=instant("2026-10-10 10:05Z"))
        .with_note("Cy takes over Ana’s penny to Eli and skips the penny to Hal.")
        .focus_on(bo)
    )
    yield expect(
        group.has_payment_count(1, after=payment("cash")),
        group.has_payment_total(penny, after=payment("cash")),
        bo.owes(dollars(22)),
        group.suggests(old_penny, *new_card_payments),
    )
    for i, row in enumerate(new_card_payments):
        yield row.sender.pays(row.recipient, row.amount, on=tournament, id=f"card-{i}").recorded_by(
            row.sender, at=instant(f"2026-10-10 10:1{i}Z")
        )
    yield expect(
        group.has_payment_count(4, after=payment("cash")),
        group.has_payment_total(dollars(44), after=payment("cash")),
        group.suggests(old_penny),
        *(person.is_settled() for person in (bo, cy, dev, eli, flo, gus)),
    )
