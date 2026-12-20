"""Two households each use one shared account. The Circle tracks all six people."""

from casebook import (
    Member,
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
    payment,
    scenario,
    transfer,
)

ana, bo, cy = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3)
dev, eli, flo = member("Dev", id=4), member("Eli", id=5), member("Flo", id=6)
people = ana, bo, cy, dev, eli, flo
outing = circle("Two households", members=people)
all_six = equal_shares(*people)
saturday = day("2026-10-17")
small = dollars(60)
large = dollars(120)
between = payment("between")
crossings = transfer(ana, eli, small), transfer(bo, flo, small), transfer(dev, cy, large)
within = transfer(ana, cy, large), transfer(dev, eli, large)


def bills(breakfast: Member) -> Steps:
    """Check each card and each person's share of five purchases totaling $720."""
    for hour, name, who, price, share in (
        (9, "breakfast", breakfast, 60, 10),
        (10, "parking", bo, 60, 10),
        (11, "admission", cy, 240, 40),
        (13, "lunch", eli, 180, 30),
        (18, "dinner", flo, 180, 30),
    ):
        bill = expense(name)
        yield who.pays_for(name, dollars(price), on=saturday, split=all_six).recorded_by(
            cy, at=instant(f"2026-10-17 {hour:02d}:00Z")
        )
        yield expect(
            bill.has_contributions({who: dollars(price)}),
            bill.has_shares(dict.fromkeys(people, dollars(share))),
        )


def households_owe_sixty() -> Steps:
    yield from bills(eli)
    yield expect(
        ana.owes(large),
        bo.owes(small),
        cy.can_collect(large),
        dev.owes(large),
        eli.can_collect(large),
        flo.can_collect(small),
        group.suggests(within[0], transfer(bo, flo, small), within[1]),
    )


def across_accounts() -> Steps:
    yield expect(
        ana.owes(small),
        bo.owes(small),
        cy.can_collect(large),
        dev.owes(large),
        eli.can_collect(small),
        flo.can_collect(small),
    )
    for index, row in enumerate(crossings):
        yield expect(group.suggests(*crossings[index:]))
        yield row.sender.pays(
            row.recipient, row.amount, on=saturday, id=f"follow-{index}"
        ).recorded_by(row.sender, at=instant(f"2026-10-17 20:0{index}Z"))
    yield expect(group.everyone_is_settled(), group.suggests())


@scenario(id="households.breakfast", start=outing)
def case_breakfast() -> Steps:
    """Ana sends Eli the $60 difference. The next three instructions move $120 each way."""
    yield from households_owe_sixty()
    yield (
        ana.pays(eli, small, on=saturday, id=between.id)
        .recorded_by(ana, at=instant("2026-10-17 19:00Z"))
        .focus_on(ana)
    )
    yield expect(
        group.has_payment_count(1), group.has_payment_total(small, sender=ana, recipient=eli)
    )
    yield from across_accounts()
    yield expect(
        group.has_payment_count(3, after=between),
        group.has_payment_total(dollars(240), after=between),
        group.has_payment_total(small, after=between, sender=ana, recipient=eli),
        group.has_payment_total(small, after=between, sender=bo, recipient=flo),
        group.has_payment_total(large, after=between, sender=dev, recipient=cy),
        group.has_payment_count(2, sender=ana, recipient=eli),
        group.has_payment_total(dollars(300)),
    )


@scenario(id="households.listed", start=outing)
def case_listed() -> Steps:
    """Bo sends Flo the $60 difference. The two remaining suggestions stay within households."""
    yield from households_owe_sixty()
    yield (
        bo.pays(flo, small, on=saturday, id=between.id)
        .recorded_by(bo, at=instant("2026-10-17 19:00Z"))
        .focus_on(ana)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(small, sender=bo, recipient=flo),
        ana.owes(large),
        bo.is_settled(),
        cy.can_collect(large),
        dev.owes(large),
        eli.can_collect(large),
        flo.is_settled(),
        group.suggests(*within),
    )


@scenario(id="households.even", start=outing)
def case_even() -> Steps:
    """When Ana bought breakfast, each account covered $360. The entire plan still crosses households."""
    yield from bills(ana)
    yield expect(group.has_payment_count(0))
    yield from across_accounts()
    yield expect(
        group.has_payment_count(3),
        group.has_payment_total(dollars(240)),
        group.has_payment_total(small, sender=ana, recipient=eli),
        group.has_payment_total(small, sender=bo, recipient=flo),
        group.has_payment_total(large, sender=dev, recipient=cy),
    )
