"""Forgiveness is limited by both members' balances when the payment is recorded.

Related design

- [Debt forgiveness](../../design/payments.md#debt-forgiveness)
- [Rejected payments](../../design/payments.md#recording)
"""

from casebook import (
    Fixture,
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
)

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev, pat = member("Cy", id=3), member("Dev", id=4), member("Pat", id=5)
saturday = day("2026-11-07")
noon = instant("2026-11-07 12:00Z")
reason = "Forgiveness exceeds the current debt or available credit."

sale = (
    expense("tickets")
    .costs(
        dollars(80),
        on=saturday,
        contributions={ana: dollars(40), cy: dollars(40)},
        split={bo: 3, dev: 1},
    )
    .recorded_by(pat, at=noon)
)
tickets = Fixture(
    id="tickets.shared_purchase",
    title="Ana and Cy pay $40 each for Bo's three tickets and Dev's one.",
    start=circle("Club", members=(ana, bo, cy, dev, pat)),
    steps=(sale,),
)
unchanged = expect(
    group.has_history(sale),
    group.has_payment_count(0),
    ana.can_collect(dollars(40)),
    cy.can_collect(dollars(40)),
    bo.owes(dollars(60)),
    dev.owes(dollars(20)),
    pat.is_settled(),
)


@scenario(id="payments.forgiveness_limited_by_credit", start=tickets)
def case_limited_by_credit() -> Steps:
    """Bo owes $60, but Ana can give up only her own $40 credit."""
    yield (
        ana.forgives(bo, cents(4_001), on=saturday, id="gift")
        .recorded_by(ana, at=noon)
        .expect_rejection(because=reason)
    )
    yield unchanged
    yield ana.forgives(bo, dollars(40), on=saturday, id="gift").recorded_by(ana, at=noon)
    yield expect(ana.is_settled(), bo.owes(dollars(20)), cy.can_collect(dollars(40)))


@scenario(id="payments.forgiveness_limited_by_debt", start=tickets)
def case_limited_by_debt() -> Steps:
    """Ana can collect $40, but Dev owes only $20."""
    yield (
        ana.forgives(dev, cents(2_001), on=saturday, id="gift")
        .recorded_by(pat, at=noon)
        .expect_rejection(because=reason)
    )
    yield unchanged
    yield ana.forgives(dev, dollars(20), on=saturday, id="gift").recorded_by(pat, at=noon)
    yield expect(dev.is_settled(), ana.can_collect(dollars(20)), pat.is_settled())


@scenario(id="payments.no_debt_or_credit", start=tickets)
def case_no_debt_or_credit() -> Steps:
    """Pat is settled, Ana and Cy both have credit, and Bo and Dev both owe money."""
    for giver, debtor in ((pat, bo), (ana, pat), (ana, cy), (bo, dev)):
        yield (
            giver.forgives(debtor, cents(1), on=saturday, id="gift")
            .recorded_by(pat, at=noon)
            .expect_rejection(because=reason)
        )
        yield unchanged


@scenario(id="payments.forgiveness_after_correction", start=circle("Lunch", members=(ana, bo)))
def case_forgiveness_after_correction() -> Steps:
    """Ana tries to record Saturday's forgiveness on Sunday.

    Tabacus rejects it because the corrected bill has already settled Bo's debt.
    """
    lunch = expense("lunch")
    bill = ana.pays_for(
        lunch.id, dollars(21), on=saturday, split=equal_weights(ana, bo)
    ).recorded_by(ana, at=noon)
    cash = bo.pays(ana, dollars(10), on=saturday, id="cash").recorded_by(bo, at=noon)
    yield bill
    yield cash
    yield expect(bo.owes(cents(50)), ana.can_collect(cents(50)))

    correction = lunch.correct(dollars(20)).recorded_by(ana, at=instant("2026-11-07 18:00Z"))
    yield correction
    yield expect(group.everyone_is_settled())
    yield (
        ana.forgives(bo, cents(50), on=saturday, id="remainder")
        .recorded_by(ana, at=instant("2026-11-08 09:00Z"))
        .expect_rejection(because=reason)
        .focus_on(bo)
    )
    yield expect(group.has_history(bill, cash, correction), group.everyone_is_settled())
