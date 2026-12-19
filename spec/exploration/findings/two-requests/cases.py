"""Two requests match different lists even though Ana always owes $100 to Dev and Flo."""

from casebook import (
    Member,
    Money,
    Steps,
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

ana, bo, cy, dev, eli, flo, gus = (
    member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Flo", "Gus"), 1)
)
club = circle("Teams", members=(ana, bo, cy, dev, eli, flo, gus))
today = day("2026-12-12")
noon = instant("2026-12-12 12:00Z")
kit = expense("equipment")
initial = {eli: cents(10002), gus: dollars(150)}
corrected = {eli: cents(10001), gus: cents(15001)}
penny, large = cents(1), cents(9999)
fixed = expect(
    ana.owes(dollars(100)),
    bo.owes(cents(10002)),
    cy.owes(dollars(350)),
    dev.can_collect(large),
    flo.can_collect(cents(20001)),
    group.has_payment_count(0),
)


def requests() -> Steps:
    """The only edit moves a penny from Eli to Gus on Cy's equipment order."""
    for team, amount, cards in (
        (ana, dollars(100), flo),
        (bo, cents(10002), {dev: dollars(50), flo: cents(5002)}),
        (cy, cents(9998), {dev: cents(4999), flo: cents(4999)}),
    ):
        shirts = expense(f"{team.name.lower()}-shirts")
        yield shirts.charge(amount, on=today, paid_by=cards, split={team: 1}).recorded_by(
            flo, at=noon
        )
        yield expect(shirts.has_shares({team: amount}))
    yield kit.charge(cents(25002), on=today, paid_by=initial, split={cy: 1}).recorded_by(
        eli, at=noon
    )
    yield fixed
    yield expect(
        kit.has_contributions(initial),
        kit.has_shares({cy: cents(25002)}),
        group.suggests(
            transfer(ana, dev, large),
            transfer(ana, flo, penny),
            transfer(bo, eli, cents(10002)),
            transfer(cy, flo, dollars(200)),
            transfer(cy, gus, dollars(150)),
        ),
    )
    yield (
        kit.correct_charge(cents(25002), paid_by=corrected)
        .recorded_by(gus, at=instant("2026-12-12 12:05Z"))
        .focus_on(ana, note="Dev used the previous list. Flo checks the list now.")
    )
    yield fixed
    yield expect(
        kit.has_contributions(corrected),
        kit.has_shares({cy: cents(25002)}),
        group.suggests(
            transfer(ana, dev, penny),
            transfer(ana, flo, large),
            transfer(bo, flo, cents(10002)),
            transfer(cy, dev, cents(9998)),
            transfer(cy, eli, cents(10001)),
            transfer(cy, gus, cents(15001)),
        ),
    )


def paid(to_dev: Money) -> Steps:
    """Both transfers happen before either reaches the ledger."""
    later = instant("2026-12-12 12:10Z")
    yield ana.pays(dev, to_dev, on=today, id="dev").recorded_by(dev, at=later)
    yield ana.pays(flo, large, on=today, id="flo").recorded_by(flo, at=later)
    yield expect(
        group.has_payment_count(2),
        group.has_payment_count(2, sender=ana),
        group.has_payment_total(to_dev, sender=ana, recipient=dev),
        group.has_payment_total(large, sender=ana, recipient=flo),
    )


def remaining(recipient: Member) -> Steps:
    """Only the recipient of Cy's $99.98 changes between these lists."""
    yield expect(
        group.suggests(
            transfer(bo, flo, cents(10002)),
            transfer(cy, recipient, cents(9998)),
            transfer(cy, eli, cents(10001)),
            transfer(cy, gus, cents(15001)),
        )
    )

    for sender, payee, value in (
        (bo, flo, 10002),
        (cy, recipient, 9998),
        (cy, eli, 10001),
        (cy, gus, 15001),
    ):
        yield sender.pays(payee, cents(value), on=today, id=f"finish-{payee.name}").recorded_by(
            sender, at=instant("2026-12-12 12:20Z")
        )
    yield expect(group.has_payment_count(6), group.everyone_is_settled(), group.suggests())


@scenario(id="teams.both_requests", start=club)
def case_both_requests() -> Steps:
    """Ana sends both requested amounts. Cy now owes her $99.98."""
    yield from requests()
    yield from paid(large)
    yield expect(
        group.has_payment_total(cents(19998)), ana.can_collect(cents(9998)), dev.is_settled()
    )
    yield from remaining(ana)
    yield expect(
        group.has_payment_total(cents(65000)),
        group.has_payment_total(cents(9998), sender=cy, recipient=ana),
    )


@scenario(id="teams.rechecked", start=club)
def case_rechecked() -> Steps:
    """Ana rechecks Dev’s request and sends him one cent. Cy owes Dev $99.98."""
    yield from requests()
    yield from paid(penny)
    yield expect(
        group.has_payment_total(dollars(100)), ana.is_settled(), dev.can_collect(cents(9998))
    )
    yield from remaining(dev)
    yield expect(
        group.has_payment_total(cents(55002)),
        group.has_payment_total(cents(9998), sender=cy, recipient=dev),
    )


# A cash deposit on a separate $900 rental. The six pairs stay fixed throughout.
rental = expense("rentals")
entry_fee = expense("registration")
cash = dollars(100)
ask = cents(10001)
later = instant("2026-12-12 13:00Z")
card_parts = {eli: cents(19998), flo: cents(20001), gus: cents(40001)}


def rentals() -> Steps:
    """Reassign the $100 deposit from Bo to Cy and finally to Dev."""
    yield eli.pays_for(entry_fee.id, cents(10003), on=today, split={ana: 1}).recorded_by(
        eli, at=noon
    )
    for payer, amounts, debts in (
        (bo, (ask, penny, penny), (200, 200, 400)),
        (cy, (penny, ask, penny), (300, 100, 400)),
        (dev, (penny, penny, ask), (300, 200, 300)),
    ):
        paid = {**card_parts, payer: cash}
        if payer == bo:
            action = rental.charge(
                dollars(900), on=today, paid_by=paid, split={bo: 3, cy: 2, dev: 4}
            )
        else:
            action = rental.correct_charge(dollars(900), paid_by=paid)
        yield action.recorded_by(payer, at=noon)
        yield expect(
            entry_fee.has_shares({ana: cents(10003)}),
            rental.has_shares({bo: dollars(300), cy: dollars(200), dev: dollars(400)}),
            rental.has_contributions(paid),
            group.has_payment_count(0),
            ana.owes(cents(10003)),
            eli.can_collect(cents(30001)),
            flo.can_collect(cents(20001)),
            gus.can_collect(cents(40001)),
            group.suggests(
                transfer(ana, eli, amounts[0]),
                transfer(ana, flo, amounts[1]),
                transfer(ana, gus, amounts[2]),
                transfer(bo, eli, dollars(debts[0])),
                transfer(cy, flo, dollars(debts[1])),
                transfer(dev, gus, dollars(debts[2])),
            ),
        )


def ana_sends(to_eli: Money, to_flo: Money, to_gus: Money) -> Steps:
    """Record one transfer for each of the three names Ana sees every time."""
    yield ana.pays(eli, to_eli, on=today, id="eli").recorded_by(ana, at=later)
    yield ana.pays(flo, to_flo, on=today, id="flo").recorded_by(ana, at=later)
    yield ana.pays(gus, to_gus, on=today, id="gus").recorded_by(ana, at=later)
    yield expect(
        group.has_payment_count(3, sender=ana),
        group.has_payment_total(to_eli, sender=ana, recipient=eli),
        group.has_payment_total(to_flo, sender=ana, recipient=flo),
        group.has_payment_total(to_gus, sender=ana, recipient=gus),
    )


def full_lists(to_eli: Money, to_gus: Money) -> Steps:
    """The other three buyers all use the last list before any payments appear."""
    yield from rentals()
    yield from ana_sends(to_eli, penny, to_gus)
    yield bo.pays(eli, dollars(300), on=today, id="bo").recorded_by(bo, at=later)
    yield cy.pays(flo, dollars(200), on=today, id="cy").recorded_by(cy, at=later)
    yield dev.pays(gus, dollars(300), on=today, id="dev").recorded_by(dev, at=later).focus_on(eli)
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(90003)),
        group.has_payment_total(cents(10003), sender=ana),
        group.has_payment_total(dollars(300), sender=bo),
        group.has_payment_total(dollars(200), sender=cy),
        group.has_payment_total(dollars(300), sender=dev),
        ana.is_settled(),
        bo.is_settled(),
        cy.is_settled(),
        dev.is_settled(),
        flo.is_settled(),
    )


@scenario(id="rentals.first_list", start=club)
def case_ana_keeps_first() -> Steps:
    """All four buyers settle their own balances. Eli must forward $100 to Gus."""
    yield from full_lists(ask, penny)
    yield expect(eli.owes(cash), gus.can_collect(cash), group.suggests(transfer(eli, gus, cash)))
    yield eli.pays(gus, cash, on=today, id="pass-on").recorded_by(eli, at=later)
    yield expect(
        group.has_payment_count(7),
        group.has_payment_total(cents(100003)),
        group.has_payment_total(cash, sender=eli, recipient=gus),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="rentals.last_list", start=club)
def case_ana_refreshes() -> Steps:
    """Checking the amounts on the last list leaves nobody forwarding money."""
    yield from full_lists(penny, ask)
    yield expect(group.everyone_is_settled(), group.suggests())


@scenario(id="rentals.three_requests", start=club)
def case_all_large_amounts() -> Steps:
    """Each organizer requests $100.01 once. Ana pays all three and gets $200 back from Bo."""
    yield from rentals()
    yield from ana_sends(ask, ask, ask)
    yield expect(
        ana.can_collect(dollars(200)),
        group.has_payment_total(cents(30003), sender=ana),
        group.suggests(
            transfer(bo, ana, dollars(200)),
            transfer(bo, flo, cash),
            transfer(cy, eli, dollars(200)),
            transfer(dev, gus, dollars(300)),
        ),
    )
    yield bo.pays(ana, dollars(200), on=today, id="return").recorded_by(bo, at=later).focus_on(ana)
    yield expect(ana.is_settled(), group.has_payment_total(dollars(200), sender=bo, recipient=ana))
    yield bo.pays(flo, cash, on=today, id="bo").recorded_by(bo, at=later)
    yield cy.pays(eli, dollars(200), on=today, id="cy").recorded_by(cy, at=later)
    yield dev.pays(gus, dollars(300), on=today, id="dev").recorded_by(dev, at=later)
    yield expect(
        group.has_payment_count(7),
        group.has_payment_total(cents(110003)),
        group.everyone_is_settled(),
        group.suggests(),
    )
