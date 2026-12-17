"""Observed ticket reimbursements when one full suggestion settles neither party."""

from casebook import (
    ActionStep,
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

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev, eli = member("Cy", id=3), member("Dev", id=4), member("Eli", id=5)
club = circle("Concert tickets", members=(ana, bo, cy, dev, eli))
saturday = day("2026-12-12")


def tickets() -> ActionStep:
    action = (
        expense("tickets")
        .charge(
            dollars(100),
            on=saturday,
            paid_by={cy: dollars(20), dev: dollars(50), eli: dollars(30)},
            split={ana: 3, bo: 2},
        )
        .recorded_by(cy, at=instant("2026-12-12 12:00Z"))
    )
    return action.expect(
        group.suggests(
            transfer(ana, cy, dollars(10)),
            transfer(ana, dev, dollars(50)),
            transfer(bo, cy, dollars(10)),
            transfer(bo, eli, dollars(30)),
        )
    )


@scenario(id="tickets.full_payment_settles_neither_member", start=club)
def case_full_middle_payment() -> Steps:
    """Ana pays Cy the suggested $10. Both keep their other instructions."""
    yield tickets()
    yield (
        ana.pays(cy, dollars(10), on=saturday, id="ana-cy")
        .recorded_by(ana, at=instant("2026-12-12 18:00Z"))
        .focus_on(ana)
    )
    yield expect(
        ana.owes(dollars(50)),
        cy.can_collect(dollars(10)),
        group.suggests(
            transfer(ana, dev, dollars(50)),
            transfer(bo, cy, dollars(10)),
            transfer(bo, eli, dollars(30)),
        ),
    )


@scenario(id="tickets.pay_dev_in_full", start=club)
def case_pay_dev_in_full() -> Steps:
    """Paying Dev the full $50 leaves Bo's two instructions intact."""
    yield tickets()
    yield (
        ana.pays(dev, dollars(50), on=saturday, id="ana-dev")
        .recorded_by(ana, at=instant("2026-12-12 18:00Z"))
        .focus_on(ana)
    )
    yield expect(
        dev.is_settled(),
        group.suggests(
            transfer(ana, cy, dollars(10)),
            transfer(bo, cy, dollars(10)),
            transfer(bo, eli, dollars(30)),
        ),
    )


@scenario(id="tickets.pay_dev_half", start=club)
def case_pay_dev_half() -> Steps:
    """Paying Dev $25 changes Bo's instructions to $15 for Cy and $25 for Dev."""
    yield tickets()
    yield ana.pays(dev, dollars(25), on=saturday, id="ana-dev").recorded_by(
        ana, at=instant("2026-12-12 18:00Z")
    )
    yield expect(
        group.suggests(
            transfer(ana, cy, dollars(5)),
            transfer(ana, eli, dollars(30)),
            transfer(bo, cy, dollars(15)),
            transfer(bo, dev, dollars(25)),
        )
    )
