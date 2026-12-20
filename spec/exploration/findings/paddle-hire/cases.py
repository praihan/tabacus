"""A full suggested payment preserves every other line of the list.

Ana sends before Dev records his payment. Cy checks just afterward.
Only the alternative story uses a destination from a simulated mistake.
"""

from casebook import (
    Steps,
    Transfer,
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

friends = tuple(
    member(n, id=i) for i, n in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Flo", "Gus", "Hal"), 1)
)
ana, bo, cy, dev, eli, flo, gus, hal = friends
club = circle("Paddle hire", members=friends)
saturday = day("2026-10-10")
ten, twenty, thirty, fifty = dollars(10), dollars(20), dollars(30), dollars(50)
ana_eli = transfer(ana, eli, ten)
ana_flo = transfer(ana, flo, ten)
ana_gus = transfer(ana, gus, thirty)
bo_eli = transfer(bo, eli, twenty)
cy_flo = transfer(cy, flo, twenty)
cy_hal = transfer(cy, hal, thirty)
dev_flo = transfer(dev, flo, fifty)
remaining = (ana_eli, ana_flo, ana_gus, bo_eli, cy_flo, cy_hal)
last_four = (ana_eli, ana_flo, bo_eli, cy_hal)
ana_records = (
    ana.pays(gus, thirty, on=saturday, id="ana")
    .recorded_by(ana, at=instant("2026-10-10 16:04Z"))
    .with_note("Ana records the $30 she sent before Dev paid.")
)


def first_payment() -> Steps:
    yield (
        expense("paddles")
        .charge(
            dollars(170),
            on=saturday,
            paid_by={eli: thirty, flo: dollars(80), gus: thirty, hal: thirty},
            split={ana: 5, bo: 2, cy: 5, dev: 5},
        )
        .recorded_by(eli, at=instant("2026-10-10 12:00Z"))
    )
    yield expect(group.suggests(*remaining, dev_flo))
    yield (
        dev.pays(flo, fifty, on=saturday, id="dev")
        .recorded_by(dev, at=instant("2026-10-10 16:02Z"))
        .focus_on(cy, note="Ana sent Gus $30 at 16:01. Cy checks the list before Ana records it.")
    )
    yield expect(
        group.suggests(*remaining), dev.is_settled(), cy.owes(fifty), gus.can_collect(thirty)
    )


def finish(plan: tuple[Transfer, ...], count: int, total: int) -> Steps:
    for j, t in enumerate(plan):
        yield expect(group.suggests(*plan[j:]))
        yield t.sender.pays(t.recipient, t.amount, on=saturday, id=f"last-{j}").recorded_by(
            t.sender, at=instant(f"2026-10-10 16:0{j + 5}Z")
        )
    yield expect(
        group.has_payment_count(count),
        group.has_payment_total(dollars(total)),
        group.has_payment_total(fifty, sender=cy),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="hire.flo", start=club)
def case_unchanged() -> Steps:
    """Dev sends Flo $50. Cy still sends Flo $20 and Gus keeps Ana’s $30."""
    yield from first_payment()
    yield cy.pays(flo, twenty, on=saturday, id="cy").recorded_by(
        cy, at=instant("2026-10-10 16:03Z")
    )
    yield ana_records
    yield expect(gus.is_settled(), group.has_payment_total(thirty, recipient=gus))
    yield from finish(last_four, 7, 170)
    yield expect(group.has_payment_count(0, sender=gus))


@scenario(id="hire.gus", start=club)
def case_changed() -> Steps:
    """If Cy sends Gus the $20 instead, Gus has to pass it on to Flo."""
    yield from first_payment()
    yield (
        cy.pays(gus, twenty, on=saturday, id="cy")
        .recorded_by(cy, at=instant("2026-10-10 16:03Z"))
        .with_note(
            "Cy pays Gus despite the suggestion. This is what the simulated shortcut would suggest."
        )
    )
    yield ana_records
    yield expect(gus.owes(twenty), group.has_payment_total(fifty, recipient=gus))
    yield from finish((*last_four, transfer(gus, flo, twenty)), 8, 190)
    yield expect(group.has_payment_total(twenty, sender=gus, recipient=flo))
