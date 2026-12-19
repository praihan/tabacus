"""Compare payment count with money forwarded under a $1 transfer minimum."""

from casebook import (
    Steps,
    Transfer,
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
    scenario,
    transfer,
)

ada, bea, cal = member("Ada", id=1), member("Bea", id=2), member("Cal", id=3)
gus, hal, ivy = member("Gus", id=4), member("Hal", id=5), member("Ivy", id=6)
dee, jay = member("Dee", id=7), member("Jay", id=8)
saturday = day("2026-12-12")


def finish(*remaining: Transfer) -> Steps:
    """Follow the remaining instructions, checking the full list after each payment."""
    for index, row in enumerate(remaining):
        yield expect(group.suggests(*remaining[index:]))
        yield row.sender.pays(
            row.recipient, row.amount, on=saturday, id=f"rest-{index}"
        ).recorded_by(row.sender, at=instant(f"2026-12-12 13:0{index + 1}Z"))
    yield expect(group.everyone_is_settled(), group.suggests())


four_buyers = (ada, bea, cal, dee)
team = circle("Workshop", members=(*four_buyers, gus, hal, ivy, jay))
team_kits = expense("team-kits")
four_cards = {gus: cents(3999), hal: cents(3999), ivy: cents(3999), jay: cents(4003)}
noon = instant("2026-12-12 12:00Z")


def four_kits() -> Steps:
    """Four $40 orders. All seven listed transfers would be sufficient without a minimum."""
    yield team_kits.charge(
        dollars(160), on=saturday, paid_by=four_cards, split=equal_shares(*four_buyers)
    ).recorded_by(gus, at=noon)
    yield expect(
        team_kits.has_contributions(four_cards),
        team_kits.has_shares({p: dollars(40) for p in four_buyers}),
        group.suggests(
            transfer(ada, gus, cents(1)),
            transfer(ada, hal, cents(3999)),
            transfer(bea, gus, cents(1)),
            transfer(bea, ivy, cents(3999)),
            transfer(cal, gus, cents(3997)),
            transfer(cal, jay, cents(3)),
            transfer(dee, jay, dollars(40)),
        ),
    )


@scenario(id="kits.seven", start=team)
def case_cheapest_seven() -> Steps:
    """Jay sends $39.97 to Ada, who already owes $40. No seven legal payments move less."""
    yield from four_kits()
    yield dee.pays(jay, dollars(40), on=saturday, id="one").recorded_by(dee, at=noon)
    yield cal.pays(jay, dollars(40), on=saturday, id="two").recorded_by(cal, at=noon)
    yield expect(jay.owes(cents(3997)), ada.owes(dollars(40)))
    yield (
        jay.pays(ada, cents(3997), on=saturday, id="three").recorded_by(jay, at=noon).focus_on(ada)
    )
    yield expect(ada.owes(cents(7997)), jay.is_settled())
    yield ada.pays(bea, cents(3998), on=saturday, id="four").recorded_by(ada, at=noon)
    yield from finish(
        transfer(ada, gus, cents(3999)),
        transfer(bea, hal, cents(3999)),
        transfer(bea, ivy, cents(3999)),
    )
    yield expect(
        group.has_payment_total(cents(7997), sender=ada),
        group.has_payment_total(cents(7998), sender=bea),
        group.has_payment_count(7),
        group.has_payment_total(cents(27992)),
    )


@scenario(id="kits.eight", start=team)
def case_eight_direct() -> Steps:
    """An eighth transfer lets every buyer send just $40."""
    yield from four_kits()
    yield ada.pays(gus, dollars(20), on=saturday, id="one").recorded_by(ada, at=noon).focus_on(ada)
    yield ada.pays(jay, dollars(20), on=saturday, id="two").recorded_by(ada, at=noon)
    yield bea.pays(gus, cents(1999), on=saturday, id="three").recorded_by(bea, at=noon)
    yield bea.pays(hal, cents(2001), on=saturday, id="four").recorded_by(bea, at=noon)
    yield cal.pays(hal, cents(1998), on=saturday, id="five").recorded_by(cal, at=noon)
    yield from finish(
        transfer(cal, ivy, cents(2002)),
        transfer(dee, ivy, cents(1997)),
        transfer(dee, jay, cents(2003)),
    )
    yield expect(
        *(group.has_payment_total(dollars(40), sender=p) for p in four_buyers),
        *(group.has_payment_total(v, recipient=p) for p, v in four_cards.items()),
        group.has_payment_count(8),
        group.has_payment_total(dollars(160)),
    )


club = circle("School club", members=(*four_buyers, gus, hal, ivy))
badges = expense("badges")


def badge_order(*, extra_cent: bool = False) -> Steps:
    """Only Hal's card changes. Ada takes the odd cent on an equal split."""
    extra = int(extra_cent)
    paid = {gus: cents(397), hal: cents(397 + extra), ivy: cents(398)}
    yield badges.charge(
        cents(1192 + extra), on=saturday, paid_by=paid, split=equal_shares(*four_buyers)
    ).recorded_by(gus, at=noon)
    yield expect(
        badges.has_contributions(paid),
        badges.has_shares(
            {ada: cents(298 + extra), bea: cents(298), cal: cents(298), dee: cents(298)}
        ),
        group.suggests(
            transfer(ada, gus, cents(99)),
            transfer(ada, hal, cents(99 + extra)),
            transfer(ada, ivy, dollars(1)),
            transfer(bea, gus, cents(298)),
            transfer(cal, hal, cents(298)),
            transfer(dee, ivy, cents(298)),
        ),
    )


@scenario(id="badges.six", start=club)
def case_hal_forwards() -> Steps:
    """Six transfers on the $11.92 order require someone to pass on at least $1.99."""
    yield from badge_order()
    yield bea.pays(hal, cents(298), on=saturday, id="one").recorded_by(bea, at=noon)
    yield cal.pays(hal, cents(298), on=saturday, id="two").recorded_by(cal, at=noon).focus_on(hal)
    yield expect(hal.owes(cents(199)), group.has_payment_total(cents(596), recipient=hal))
    yield hal.pays(gus, cents(199), on=saturday, id="three").recorded_by(hal, at=noon)
    yield from finish(
        transfer(ada, gus, cents(198)),
        transfer(ada, ivy, dollars(1)),
        transfer(dee, ivy, cents(298)),
    )
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(1391)),
        group.has_payment_total(cents(199), sender=hal),
        *(group.has_payment_total(cents(298), sender=p) for p in four_buyers),
    )


@scenario(id="badges.seven", start=club)
def case_bea_forwards() -> Steps:
    """A seventh transfer gets the extra money down to $1, all through Bea."""
    yield from badge_order()
    yield ada.pays(bea, dollars(1), on=saturday, id="one").recorded_by(ada, at=noon).focus_on(bea)
    yield expect(bea.owes(cents(398)), ada.owes(cents(198)))
    yield ada.pays(gus, cents(198), on=saturday, id="two").recorded_by(ada, at=noon)
    yield bea.pays(gus, cents(199), on=saturday, id="three").recorded_by(bea, at=noon)
    yield bea.pays(hal, cents(199), on=saturday, id="four").recorded_by(bea, at=noon)
    yield from finish(
        transfer(cal, hal, cents(198)),
        transfer(cal, ivy, dollars(1)),
        transfer(dee, ivy, cents(298)),
    )
    yield expect(
        group.has_payment_count(7),
        group.has_payment_total(cents(1292)),
        group.has_payment_total(dollars(1), recipient=bea),
        group.has_payment_total(cents(398), sender=bea),
        *(group.has_payment_total(cents(298), sender=p) for p in (ada, cal, dee)),
    )


@scenario(id="badges.penny", start=club)
def case_higher_price() -> Steps:
    """For $11.93 Ada can send Gus $1.99 instead of 99¢. Every remaining suggestion works."""
    yield from badge_order(extra_cent=True)
    yield ada.pays(gus, cents(199), on=saturday, id="one").recorded_by(ada, at=noon).focus_on(ada)
    yield expect(ada.owes(dollars(1)), gus.can_collect(cents(198)))
    yield from finish(
        transfer(ada, hal, dollars(1)),
        transfer(bea, gus, cents(198)),
        transfer(bea, ivy, dollars(1)),
        transfer(cal, hal, cents(298)),
        transfer(dee, ivy, cents(298)),
    )
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(1193)),
        group.has_payment_total(cents(299), sender=ada),
        *(group.has_payment_total(cents(298), sender=p) for p in (bea, cal, dee)),
        group.has_payment_total(cents(397), recipient=gus),
        *(group.has_payment_total(cents(398), recipient=p) for p in (hal, ivy)),
    )
