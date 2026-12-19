"""A price correction changes who gets the leftover cents on one settled receipt."""

from casebook import (
    Fixture,
    Member,
    Money,
    Steps,
    cents,
    circle,
    day,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
groceries = expense("groceries")
friday = day("2026-12-11")
corrected_at = instant("2026-12-12 10:00Z")

settled = Fixture(
    id="groceries.settled",
    title="Jo and Leo reimbursed Maya for their shares of $70.03",
    start=circle("Household", members=(maya, jo, leo)),
    steps=(
        maya.pays_for(
            groceries.id, cents(7_003), on=friday, split={maya: 3, jo: 3, leo: 1}
        ).recorded_by(maya, at=instant("2026-12-11 14:00Z")),
        jo.pays(maya, cents(3_001), on=friday, id="jo-paid").recorded_by(
            jo, at=instant("2026-12-11 15:00Z")
        ),
        leo.pays(maya, cents(1_001), on=friday, id="leo-paid").recorded_by(
            leo, at=instant("2026-12-11 15:05Z")
        ),
    ),
)

before_correction = expect(
    groceries.has_shares({maya: cents(3_001), jo: cents(3_001), leo: cents(1_001)}),
    group.everyone_is_settled(),
    group.suggests(),
)
original_payments = expect(
    payment("jo-paid").has_amount(cents(3_001)),
    payment("leo-paid").has_amount(cents(1_001)),
)


@scenario(id="groceries.one_cent_more", start=settled)
def case_one_cent_more() -> Steps:
    """Raising the bill to $70.04 leaves Leo a penny to collect from Jo."""
    yield before_correction
    yield groceries.correct_charge(cents(7_004)).recorded_by(maya, at=corrected_at).focus_on(leo)
    yield original_payments
    yield expect(
        groceries.has_contributions({maya: cents(7_004)}),
        groceries.has_shares({maya: cents(3_002), jo: cents(3_002), leo: cents(1_000)}),
        maya.is_settled(),
        jo.owes(cents(1)),
        leo.can_collect(cents(1)),
        group.suggests(transfer(jo, leo, cents(1))),
    )


@scenario(id="groceries.two_cents_more", start=settled)
def case_two_cents_more() -> Steps:
    """Raising the bill to $70.05 keeps Leo settled and sends Jo’s penny to Maya."""
    yield before_correction
    yield groceries.correct_charge(cents(7_005)).recorded_by(maya, at=corrected_at).focus_on(leo)
    yield original_payments
    yield expect(
        groceries.has_contributions({maya: cents(7_005)}),
        groceries.has_shares({maya: cents(3_002), jo: cents(3_002), leo: cents(1_001)}),
        maya.can_collect(cents(1)),
        jo.owes(cents(1)),
        leo.is_settled(),
        group.suggests(transfer(jo, maya, cents(1))),
    )


mia, cal = member("Mia", id=1), member("Cal", id=3)
dev, eli = member("Dev", id=4), member("Eli", id=5)
bags = expense("bags")
delivery = Fixture(
    id="delivery.settled",
    title="Mia and Jo each take one bag. Cal, Dev and Eli take three each.",
    start=circle("Delivery", members=(mia, jo, cal, dev, eli)),
    steps=(
        mia.pays_for(
            bags.id, cents(11_005), on=friday, split={mia: 1, jo: 1, cal: 3, dev: 3, eli: 3}
        ).recorded_by(mia, at=instant("2026-12-11 14:00Z")),
        *(
            buyer.pays(mia, cents(amount), on=friday, id=buyer.name).recorded_by(
                buyer, at=instant("2026-12-11 15:00Z")
            )
            for buyer, amount in ((jo, 1_001), (cal, 3_001), (dev, 3_001), (eli, 3_001))
        ),
    ),
)
one_bag, three_bags = cents(1_001), cents(3_001)
settled_delivery = expect(
    bags.has_shares({mia: one_bag, jo: one_bag, cal: three_bags, dev: three_bags, eli: three_bags}),
    group.everyone_is_settled(),
    group.suggests(),
)


def correct_delivery(price: Money) -> Steps:
    """Keep all four original payments when Mia corrects the receipt."""
    yield settled_delivery
    edit = bags.correct_charge(price).recorded_by(mia, at=corrected_at)
    yield edit.focus_on(mia)
    yield expect(
        bags.has_contributions({mia: price}),
        group.has_history(*delivery.steps, edit),
        group.has_payment_count(4),
        group.has_payment_total(cents(10_004), recipient=mia),
    )


@scenario(id="delivery.up", start=delivery)
def case_delivery_up() -> Steps:
    """Raising the total by one cent gives Mia two cents to collect and Jo one."""
    yield from correct_delivery(cents(11_006))
    small, large = cents(1_000), cents(3_002)
    yield expect(
        bags.has_shares({mia: small, jo: small, cal: large, dev: large, eli: large}),
        group.has_balances(
            {mia: cents(2), jo: cents(1), cal: cents(-1), dev: cents(-1), eli: cents(-1)}
        ),
        group.suggests(
            transfer(cal, mia, cents(1)), transfer(dev, mia, cents(1)), transfer(eli, jo, cents(1))
        ),
    )


@scenario(id="delivery.down", start=delivery)
def case_delivery_down() -> Steps:
    """Lowering the total by one cent leaves only Mia and Jo unsettled."""
    yield from correct_delivery(cents(11_004))
    yield expect(
        bags.has_shares(
            {mia: one_bag, jo: cents(1_000), cal: three_bags, dev: three_bags, eli: three_bags}
        ),
        group.has_balances(
            {mia: cents(-1), jo: cents(1), cal: cents(0), dev: cents(0), eli: cents(0)}
        ),
        group.suggests(transfer(mia, jo, cents(1))),
    )


flo, gus, hal = member("Flo", id=6), member("Gus", id=7), member("Hal", id=8)
volunteers = (flo, gus, hal)
buyers = (cal, dev, eli)
opening_cards = {mia: cents(2_002), flo: three_bags, gus: three_bags, hal: three_bags}
four_cards = Fixture(
    id="delivery.four_cards",
    title="Mia covers both single bags and three other members pay for the three larger orders.",
    start=circle("Delivery", members=(mia, jo, *buyers, *volunteers)),
    steps=(
        bags.charge(
            cents(11_005),
            on=friday,
            paid_by=opening_cards,
            split={mia: 1, jo: 1, cal: 3, dev: 3, eli: 3},
        ).recorded_by(mia, at=instant("2026-12-11 14:00Z")),
    ),
)


def add_penny(payer: Member) -> Steps:
    """Correct one card while all eight members still have open balances."""
    yield expect(
        bags.has_contributions(opening_cards),
        bags.has_shares(
            {mia: one_bag, jo: one_bag, cal: three_bags, dev: three_bags, eli: three_bags}
        ),
        group.suggests(
            transfer(jo, mia, one_bag),
            transfer(cal, flo, three_bags),
            transfer(dev, gus, three_bags),
            transfer(eli, hal, three_bags),
        ),
    )
    cards = opening_cards | {payer: cents(opening_cards[payer].cents + 1)}
    yield (
        bags.correct_charge(cents(11_006), paid_by=cards)
        .recorded_by(mia, at=corrected_at)
        .focus_on(mia)
    )
    yield expect(
        bags.has_contributions(cards),
        bags.has_shares(
            {
                mia: cents(1_000),
                jo: cents(1_000),
                cal: cents(3_002),
                dev: cents(3_002),
                eli: cents(3_002),
            }
        ),
        group.has_payment_count(0),
    )


@scenario(id="delivery.mias_card", start=four_cards)
def case_mias_card() -> Steps:
    """The shortest plan grows from four payments to seven when Mia paid the extra penny."""
    yield from add_penny(mia)
    yield expect(
        mia.can_collect(cents(1_003)),
        group.suggests(
            transfer(jo, mia, cents(1_000)),
            transfer(cal, mia, cents(1)),
            transfer(cal, flo, three_bags),
            transfer(dev, mia, cents(1)),
            transfer(dev, gus, three_bags),
            transfer(eli, mia, cents(1)),
            transfer(eli, hal, three_bags),
        ),
    )


@scenario(id="delivery.flos_card", start=four_cards)
def case_flos_card() -> Steps:
    """Putting the additional penny on Flo's card preserves one exact match."""
    yield from add_penny(flo)
    yield expect(
        mia.can_collect(cents(1_002)),
        group.suggests(
            transfer(jo, mia, cents(1_000)),
            transfer(cal, mia, cents(1)),
            transfer(cal, gus, three_bags),
            transfer(dev, mia, cents(1)),
            transfer(dev, hal, three_bags),
            transfer(eli, flo, cents(3_002)),
        ),
    )


# A receipt can more than triple and a participant's cost can fall to zero.
album = expense("album")
albums = circle("Photo club", members=(mia, jo, cal, dev, eli))
others = (cal, dev, eli)
normal = tuple(transfer(m, jo, cents(750)) for m in others)


def revise_album(price: int, small: int) -> Steps:
    """Mia stores one photo and each of the other four people stores 1,250."""
    yield jo.pays_for(
        album.id, cents(1001), on=friday, split={mia: 1, jo: 1250, cal: 1250, dev: 1250, eli: 1250}
    ).recorded_by(jo, at=instant("2026-12-11 14:00Z"))
    yield expect(
        album.has_shares(
            {mia: cents(1), jo: cents(250), cal: cents(250), dev: cents(250), eli: cents(250)}
        ),
        group.suggests(transfer(mia, jo, cents(1)), *(transfer(m, jo, cents(250)) for m in others)),
    )
    for person, value in ((mia, 1), (cal, 250), (dev, 250), (eli, 250)):
        yield person.pays(jo, cents(value), on=friday, id=person.name).recorded_by(
            person, at=instant("2026-12-11 15:00Z")
        )
    yield expect(group.everyone_is_settled(), group.suggests())
    yield album.correct_charge(cents(price)).recorded_by(jo, at=corrected_at).focus_on(mia)
    yield expect(
        album.has_contributions({jo: cents(price)}),
        album.has_shares(
            {
                mia: cents(small),
                jo: cents(1000),
                cal: cents(1000),
                dev: cents(1000),
                eli: cents(1000),
            }
        ),
        group.has_payment_count(4),
        group.has_payment_total(cents(751)),
        group.has_payment_total(cents(1), sender=mia),
    )


@scenario(id="album.forty", start=albums)
def case_album_forty() -> Steps:
    """At $40 Mia gets her penny back from Cal."""
    yield from revise_album(4000, 0)
    yield expect(
        mia.can_collect(cents(1)),
        jo.can_collect(cents(2249)),
        group.suggests(transfer(cal, mia, cents(1)), transfer(cal, jo, cents(749)), *normal[1:]),
    )


@scenario(id="album.forty_plus_one", start=albums)
def case_album_forty_plus_one() -> Steps:
    """One cent higher and Mia still covers the penny she sent."""
    yield from revise_album(4001, 1)
    yield expect(mia.is_settled(), jo.can_collect(cents(2250)), group.suggests(*normal))
