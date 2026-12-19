"""Flo's payment is delayed. Which cardholder waits for her $40?"""

from casebook import (
    Fixture,
    Member,
    Steps,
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

ana, bo, cy, dev, eli, flo = (
    member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Flo"), 1)
)
friday, saturday = day("2026-12-11"), day("2026-12-12")
costume, tickets = expense("costume"), expense("tickets")
cards = {cy: dollars(30), dev: dollars(40)}
club = Fixture(
    id="club.costume",
    title="Cy and Dev pay for Ana’s $70 costume.",
    start=circle("Theater club", members=(ana, bo, cy, dev, eli, flo)),
    steps=(
        costume.charge(dollars(70), on=friday, paid_by=cards, split={ana: 1}).recorded_by(
            cy, at=instant("2026-12-11 17:00Z")
        ),
    ),
)
ana_to_cy = transfer(ana, cy, dollars(30))
ana_to_dev = transfer(ana, dev, dollars(40))
on_friday = expect(
    costume.has_contributions(cards),
    costume.has_shares({ana: dollars(70)}),
    group.suggests(ana_to_cy, ana_to_dev),
)
booking = eli.pays_for(tickets.id, dollars(70), on=saturday, split={bo: 3, flo: 4}).recorded_by(
    eli, at=instant("2026-12-12 10:00Z")
)
ticket_costs = expect(
    tickets.has_contributions({eli: dollars(70)}),
    tickets.has_shares({bo: dollars(30), flo: dollars(40)}),
)


def wait_for_flo(person: Member, count: int) -> Steps:
    """Only one $40 transfer is missing until Friday."""
    yield expect(
        ana.is_settled(),
        bo.is_settled(),
        cy.is_settled(),
        flo.owes(dollars(40)),
        person.can_collect(dollars(40)),
        group.has_payment_count(count),
        group.has_payment_total(dollars(100)),
        group.has_payment_total(dollars(70), sender=ana),
        group.has_payment_total(dollars(30), sender=bo),
        group.has_payment_count(0, sender=flo),
        group.suggests(transfer(flo, person, dollars(40))),
    )
    yield flo.pays(person, dollars(40), on=day("2026-12-18"), id="flo").recorded_by(
        flo, at=instant("2026-12-18 10:00Z")
    )
    yield expect(
        group.has_payment_count(count + 1),
        group.has_payment_total(dollars(140)),
        group.has_payment_total(dollars(40), sender=flo, recipient=person),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="club.saturday", start=club)
def case_saturday() -> Steps:
    """Ana waits for Saturday’s plan. Dev has to wait for Flo’s ticket money."""
    yield on_friday
    yield booking
    yield ticket_costs
    yield expect(
        group.suggests(
            transfer(ana, eli, dollars(70)),
            transfer(bo, cy, dollars(30)),
            transfer(flo, dev, dollars(40)),
        )
    )
    yield ana.pays(eli, dollars(70), on=saturday, id="ana").recorded_by(
        ana, at=instant("2026-12-12 11:00Z")
    )
    yield (
        bo.pays(cy, dollars(30), on=saturday, id="bo")
        .recorded_by(bo, at=instant("2026-12-12 12:00Z"))
        .focus_on(dev, note="Flo can pay for her ticket next Friday.")
    )
    yield expect(eli.is_settled(), group.has_payment_count(0, recipient=dev))
    yield from wait_for_flo(dev, 2)


@scenario(id="club.friday", start=club)
def case_friday() -> Steps:
    """Ana follows Friday’s plan right away. Eli waits for Flo’s ticket money."""
    yield on_friday
    yield ana.pays(cy, dollars(30), on=friday, id="ana-cy").recorded_by(
        ana, at=instant("2026-12-11 18:00Z")
    )
    yield ana.pays(dev, dollars(40), on=friday, id="ana-dev").recorded_by(
        ana, at=instant("2026-12-11 18:05Z")
    )
    yield expect(group.everyone_is_settled(), group.suggests())
    yield booking
    yield ticket_costs
    yield expect(group.suggests(transfer(bo, eli, dollars(30)), transfer(flo, eli, dollars(40))))
    yield (
        bo.pays(eli, dollars(30), on=saturday, id="bo")
        .recorded_by(bo, at=instant("2026-12-12 12:00Z"))
        .focus_on(dev, note="Flo can pay for her ticket next Friday.")
    )
    yield expect(dev.is_settled(), group.has_payment_total(dollars(40), recipient=dev))
    yield from wait_for_flo(eli, 3)


gem, hal, ira = member("Gem", id=7), member("Hal", id=8), member("Ira", id=9)
ensemble = circle("Ensemble", members=(ana, bo, cy, dev, eli, flo, gem, hal, ira))


@scenario(id="club.distinct_amounts", start=ensemble)
def case_distinct_amounts() -> Steps:
    """Nine distinct balances still leave two costume cardholders waiting for Flo."""
    costumes = expense("costumes")
    slips = {cy: dollars(10), dev: dollars(20), hal: dollars(50), ira: dollars(60)}
    yield costumes.charge(
        dollars(140), on=friday, paid_by=slips, split={ana: 4, gem: 10}
    ).recorded_by(ana, at=instant("2026-12-11 17:00Z"))
    yield expect(
        costumes.has_contributions(slips),
        costumes.has_shares({ana: dollars(40), gem: dollars(100)}),
        group.suggests(
            transfer(ana, cy, dollars(10)),
            transfer(ana, dev, dollars(20)),
            transfer(ana, hal, dollars(10)),
            transfer(gem, hal, dollars(40)),
            transfer(gem, ira, dollars(60)),
        ),
    )
    yield eli.pays_for(tickets.id, dollars(140), on=saturday, split={bo: 3, flo: 11}).recorded_by(
        eli, at=instant("2026-12-12 10:00Z")
    )
    waiting = (transfer(flo, hal, dollars(50)), transfer(flo, ira, dollars(60)))
    yield expect(
        tickets.has_contributions({eli: dollars(140)}),
        tickets.has_shares({bo: dollars(30), flo: dollars(110)}),
        group.suggests(
            transfer(ana, eli, dollars(40)),
            transfer(bo, cy, dollars(10)),
            transfer(bo, dev, dollars(20)),
            *waiting,
            transfer(gem, eli, dollars(100)),
        ),
    )
    for sender, recipient, amount in ((ana, eli, 40), (bo, cy, 10), (bo, dev, 20)):
        yield sender.pays(recipient, dollars(amount), on=saturday, id=recipient.name).recorded_by(
            sender, at=instant("2026-12-12 11:00Z")
        )
    yield (
        gem.pays(eli, dollars(100), on=saturday, id="gem")
        .recorded_by(gem, at=instant("2026-12-12 12:00Z"))
        .focus_on(hal, note="Everyone except Flo has paid.")
    )
    yield expect(
        group.has_payment_count(4),
        group.has_payment_total(dollars(170)),
        group.has_payment_total(dollars(140), recipient=eli),
        eli.is_settled(),
        hal.can_collect(dollars(50)),
        ira.can_collect(dollars(60)),
        flo.owes(dollars(110)),
        group.suggests(*waiting),
    )
