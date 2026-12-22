"""Build a settlement plan one payment at a time.

Choose the largest possible payment, then the lowest eligible sender and
recipient IDs. This can take an extra payment even when an exact match exists.

Related design

- [Constructing settlement plans](../../design/settlement.md#plans)
- [Small balances](../../design/settlement.md#small-balances)
- [Debt forgiveness](../../design/payments.md#debt-forgiveness)
- [Stability](../../design/settlement.md#stability)
- [Changes to suggested recipients](../../design/settlement.md#recipients)
"""

from casebook import (
    ActionStep,
    Fixture,
    Money,
    PaymentKind,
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
    payment,
    scenario,
    suggested_payment,
)

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
club = circle("Club", members=(dev, cy, bo, ana))
lunch_day = day("2026-10-10")


@scenario(id="settlement.largest_payment_first", start=club)
def case_largest_payment_first() -> Steps:
    """Only Bo can send $2 and only Cy can receive it. That leaves Ana to pay Dev $1."""
    yield dev.pays(ana, dollars(1), on=day("2026-05-01"), id="dev-advance").recorded_by(
        dev, at=instant("2026-05-01 10:00Z")
    )
    yield cy.pays(bo, dollars(2), on=day("2026-05-01"), id="cy-advance").recorded_by(
        cy, at=instant("2026-05-01 11:00Z")
    )

    yield expect(
        group.suggests(
            suggested_payment(ana, dev, dollars(1)), suggested_payment(bo, cy, dollars(2))
        )
    )


@scenario(id="settlement.member_ids_break_ties", start=club)
def case_member_ids_break_ties() -> Steps:
    """All four pairings allow a $1 payment. Ana and Cy have the lowest eligible IDs."""
    yield dev.pays(ana, dollars(1), on=day("2026-05-01"), id="dev-advance").recorded_by(
        dev, at=instant("2026-05-01 10:00Z")
    )
    yield cy.pays(bo, dollars(1), on=day("2026-05-01"), id="cy-advance").recorded_by(
        cy, at=instant("2026-05-01 11:00Z")
    )

    yield expect(
        group.suggests(
            suggested_payment(ana, cy, dollars(1)), suggested_payment(bo, dev, dollars(1))
        )
    )

    # Ana returns Dev's advance directly. Both suggestions were for $1.
    yield ana.pays(dev, dollars(1), on=day("2026-05-01"), id="ana-returns").recorded_by(
        ana, at=instant("2026-05-01 12:00Z")
    )
    yield expect(
        group.has_payment_count(3),
        group.has_payment_total(dollars(1), sender=ana, recipient=dev),
        ana.is_settled(),
        dev.is_settled(),
        bo.owes(dollars(1)),
        cy.can_collect(dollars(1)),
        group.suggests(suggested_payment(bo, cy, dollars(1))),
    )


def _coffee_and_lunch() -> Steps:
    yield dev.pays_for("coffee", dollars(10), on=lunch_day, split={ana: 1}).recorded_by(
        dev, at=instant("2026-10-10 09:00Z")
    )
    yield cy.pays_for("lunch", dollars(20), on=lunch_day, split={bo: 1}).recorded_by(
        cy, at=instant("2026-10-10 12:00Z")
    )
    yield expect(
        group.suggests(
            suggested_payment(ana, dev, dollars(10)), suggested_payment(bo, cy, dollars(20))
        )
    )


def pay_toward_lunch(amount: Money, *, id: str) -> ActionStep:
    action = bo.pays(cy, amount, on=lunch_day, id=id).recorded_by(
        bo, at=instant("2026-10-10 13:00Z")
    )
    return action.expect(ana.owes(dollars(10)))


@scenario(id="settlement.below_half_keeps_recipients", start=club)
def case_below_half_keeps_recipients() -> Steps:
    """Bo pays $9 of his $20 lunch bill and Tabacus still suggests Ana pay Dev for coffee.

    Bo still owes $11. Only Cy can collect that much.
    """
    yield from _coffee_and_lunch()
    yield pay_toward_lunch(dollars(9), id="part")
    yield expect(
        group.suggests(
            suggested_payment(ana, dev, dollars(10)), suggested_payment(bo, cy, dollars(11))
        )
    )


@scenario(id="settlement.half_payment_changes_both_recipients", start=club)
def case_half_payment_changes_both_recipients() -> Steps:
    """Bo pays $10 of his $20 lunch bill and Ana’s suggested recipient changes to Cy.

    Both senders owe $10 and both recipients can collect $10. Ana and Cy
    have the lowest IDs. Giving Dev priority as the earlier suggestion
    would make the plan depend on payment history.
    """
    yield from _coffee_and_lunch()
    yield pay_toward_lunch(dollars(10), id="half")
    yield expect(
        group.suggests(
            suggested_payment(ana, cy, dollars(10)), suggested_payment(bo, dev, dollars(10))
        )
    )


@scenario(id="settlement.actual_recipient_differs", start=circle("Weekend", members=(ana, bo, cy)))
def case_cy_pays_bo_instead() -> Steps:
    """Cy pays Bo instead of Ana. Bo now owes Ana the money."""
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    yield ana.pays_for("cabin", dollars(30), on=saturday, split={bo: 1}).recorded_by(ana, at=noon)
    yield bo.pays_for("car", dollars(30), on=saturday, split={cy: 1}).recorded_by(bo, at=noon)
    yield expect(
        bo.is_settled(),
        group.suggests(suggested_payment(cy, ana, dollars(30))),
    )

    yield cy.pays(bo, dollars(30), on=saturday, id="car-payment").recorded_by(
        cy, at=instant("2026-11-07 18:00Z")
    )
    yield expect(
        cy.is_settled(),
        bo.owes(dollars(30)),
        group.suggests(suggested_payment(bo, ana, dollars(30))),
    )

    # Bo passes on the $30. Both transfers belong in the ledger.
    yield bo.pays(ana, dollars(30), on=saturday, id="cabin-payment").recorded_by(
        bo, at=instant("2026-11-07 18:10Z")
    )
    yield expect(
        group.has_payment_count(2),
        group.has_payment_total(dollars(60)),
        group.has_payment_total(dollars(30), sender=cy, recipient=bo),
        group.has_payment_total(dollars(30), sender=bo, recipient=ana),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="settlement.lowest_eligible_sender", start=club)
def case_lowest_eligible_sender() -> Steps:
    """Ana and Bo each owe $20. Cy can collect $30 and Dev $10.

    The largest possible payment is $20. Both senders qualify, so Ana's
    lower member ID gives her the payment to Cy. Bo splits his $20
    between the two remaining credits.
    """
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    yield cy.pays_for("supplies", dollars(30), on=saturday, split={ana: 1, bo: 2}).recorded_by(
        cy, at=noon
    )
    yield dev.pays_for("postage", dollars(10), on=saturday, split={ana: 1}).recorded_by(
        dev, at=noon
    )

    yield expect(
        group.has_balances(
            {
                ana: dollars(-20),
                bo: dollars(-20),
                cy: dollars(30),
                dev: dollars(10),
            }
        ),
        group.suggests(
            suggested_payment(ana, cy, dollars(20)),
            suggested_payment(bo, cy, dollars(10)),
            suggested_payment(bo, dev, dollars(10)),
        ),
    )


@scenario(
    id="settlement.plan_keeps_last_cent",
    start=circle("Workshop", members=(ana, bo, cy, dev)),
)
def case_plan_keeps_last_cent() -> Steps:
    """Tabacus suggests Bo pay Cy $39.99 and Dev one cent for his $40 tool kit.

    Ana's $40 covers all but one cent of Dev's card payment. The plan
    includes that cent even when it is the only amount left to settle.
    """
    saturday = day("2026-12-12")
    yield (
        expense("tool-kits")
        .costs(
            dollars(80),
            on=saturday,
            contributions={cy: cents(3_999), dev: cents(4_001)},
            split=equal_weights(ana, bo),
        )
        .recorded_by(cy, at=instant("2026-12-12 12:00Z"))
        .focus_on(bo)
    )
    to_cy = suggested_payment(bo, cy, cents(3_999))
    last_cent = suggested_payment(bo, dev, cents(1))
    yield expect(
        bo.owes(dollars(40)),
        dev.can_collect(cents(4_001)),
        group.suggests(suggested_payment(ana, dev, dollars(40)), to_cy, last_cent),
    )

    yield ana.pays(dev, dollars(40), on=saturday, id="ana-dev").recorded_by(
        ana, at=instant("2026-12-12 13:00Z")
    )
    yield expect(bo.owes(dollars(40)), dev.can_collect(cents(1)), group.suggests(to_cy, last_cent))

    yield bo.pays(cy, cents(3_999), on=saturday, id="bo-cy").recorded_by(
        bo, at=instant("2026-12-12 13:05Z")
    )
    yield expect(bo.owes(cents(1)), dev.can_collect(cents(1)), group.suggests(last_cent))

    yield bo.pays(dev, cents(1), on=saturday, id="bo-dev").recorded_by(
        bo, at=instant("2026-12-12 13:10Z")
    )
    yield expect(group.everyone_is_settled(), group.suggests())


september = day("2026-09-01")
balls = cy.pays_for("balls", cents(1_050), on=september, split={bo: 1}).recorded_by(
    cy, at=instant("2026-09-01 17:00Z")
)
cash = bo.pays(cy, dollars(10), on=september, id="cash").recorded_by(
    bo, at=instant("2026-09-01 18:00Z")
)
tennis = Fixture(
    id="tennis.change",
    title="Cy buys a $10.50 pack of tennis balls for Bo. Bo hands Cy $10.",
    start=circle("Tennis", members=(ana, bo, cy, dev)),
    steps=(balls, cash),
)
outstanding = expect(
    expense("balls").has_shares({bo: cents(1_050)}),
    group.has_payment_count(1),
    group.has_payment_total(dollars(10), sender=bo, recipient=cy),
    payment("cash").has_kind(PaymentKind.ORDINARY),
    bo.owes(cents(50)),
    cy.can_collect(cents(50)),
    group.suggests(suggested_payment(bo, cy, cents(50))),
)
courts = expense("courts")
cards = {cy: dollars(100), dev: dollars(100)}
booking = courts.costs(
    dollars(200), on=day("2026-10-01"), contributions=cards, split=equal_weights(ana, bo)
).recorded_by(dev, at=instant("2026-10-01 09:00Z"))
court_booking = booking.focus_on(
    ana, note="Cy and Dev each pay $100 to book courts for Ana and Bo."
)
court_shares = expect(
    courts.has_contributions(cards),
    courts.has_shares({ana: dollars(100), bo: dollars(100)}),
    ana.owes(dollars(100)),
    dev.can_collect(dollars(100)),
)


@scenario(id="settlement.small_balance_carries_forward", start=tennis)
def case_small_balance_carries_forward() -> Steps:
    """Bo carries 50 cents into October. Ana's $100 goes to Dev.

    Bo still owes Cy 50 cents for tennis balls. After the court booking,
    only Bo can send $100.50 and only Cy can collect it. That leaves Ana
    to pay Dev.
    """
    yield outstanding
    yield court_booking
    yield court_shares
    yield expect(
        group.has_history(balls, cash, booking),
        group.has_payment_count(1),
        group.has_payment_total(dollars(10), sender=bo, recipient=cy),
        bo.owes(cents(10_050)),
        cy.can_collect(cents(10_050)),
        group.suggests(
            suggested_payment(ana, dev, dollars(100)), suggested_payment(bo, cy, cents(10_050))
        ),
    )


@scenario(id="settlement.small_balance_forgiven", start=tennis)
def case_small_balance_forgiven() -> Steps:
    """Cy forgives Bo's 50 cents in September. Ana's $100 goes to Cy in October.

    The court booking leaves both players owing $100 and both organizers
    due $100. Ana and Cy have the lower IDs on their respective sides.
    """
    yield outstanding
    change = payment("change")
    waived = cy.forgives(bo, cents(50), on=september, id=change.id).recorded_by(
        cy, at=instant("2026-09-01 18:01Z")
    )
    yield waived
    yield expect(group.everyone_is_settled(), group.suggests())

    yield court_booking
    yield court_shares
    yield expect(
        group.has_history(balls, cash, waived, booking),
        group.has_payment_count(2),
        group.has_payment_total(cents(1_050), sender=bo, recipient=cy),
        change.has_kind(PaymentKind.FORGIVENESS),
        change.has_applied_amount(cents(50)),
        bo.owes(dollars(100)),
        cy.can_collect(dollars(100)),
        group.suggests(
            suggested_payment(ana, cy, dollars(100)), suggested_payment(bo, dev, dollars(100))
        ),
    )


eli, flo = member("Eli", id=5), member("Flo", id=6)


@scenario(
    id="settlement.sixteen_passes",
    start=circle("Skating", members=(ana, bo, cy, dev, eli, flo)),
)
def case_sixteen_passes() -> Steps:
    """Tabacus suggests Dev pay Eli $60 even though Flo can collect more.

    Four families order sixteen $10 passes. Both volunteers can collect
    Dev's entire $60. Eli has the lower ID, leaving Flo's $90 for Bo and Cy.
    """
    yield (
        expense("family-passes")
        .costs(
            dollars(160),
            on=day("2026-11-07"),
            contributions={eli: dollars(70), flo: dollars(90)},
            split={ana: 1, bo: 4, cy: 5, dev: 6},
        )
        .recorded_by(eli, at=instant("2026-11-07 10:00Z"))
        .focus_on(bo)
    )
    yield expect(
        group.has_balances(
            {
                ana: dollars(-10),
                bo: dollars(-40),
                cy: dollars(-50),
                dev: dollars(-60),
                eli: dollars(70),
                flo: dollars(90),
            }
        ),
        group.suggests(
            suggested_payment(ana, eli, dollars(10)),
            suggested_payment(bo, flo, dollars(40)),
            suggested_payment(cy, flo, dollars(50)),
            suggested_payment(dev, eli, dollars(60)),
        ),
    )


lunch_club = circle("Club", members=(ana, bo, cy, dev, eli, flo))


@scenario(id="settlement.sender_before_recipient", start=lunch_club)
def case_sender_before_recipient() -> Steps:
    """The plan pairs Ana with Eli and splits Cy's $40 between Dev and Flo.

    The plan assigns Bo's $50 to Eli and $30 of Cy's debt to Dev.
    That leaves Ana and Cy owing $10 each and Eli and Flo due $10 each.
    Ana and Eli have the lowest remaining IDs on their respective sides.
    """
    yield (
        expense("lunches")
        .costs(
            dollars(100),
            on=lunch_day,
            contributions={dev: dollars(30), eli: dollars(60), flo: dollars(10)},
            split={ana: 1, bo: 5, cy: 4},
        )
        .recorded_by(eli, at=instant("2026-10-10 12:00Z"))
        .focus_on(cy)
    )
    yield expect(
        group.has_balances(
            {
                ana: dollars(-10),
                bo: dollars(-50),
                cy: dollars(-40),
                dev: dollars(30),
                eli: dollars(60),
                flo: dollars(10),
            }
        ),
        group.suggests(
            suggested_payment(ana, eli, dollars(10)),
            suggested_payment(bo, eli, dollars(50)),
            suggested_payment(cy, dev, dollars(30)),
            suggested_payment(cy, flo, dollars(10)),
        ),
    )


@scenario(id="settlement.recipients_tie_after_first_payment", start=lunch_club)
def case_recipients_tie_after_first_payment() -> Steps:
    """The plan assigns Dev's $40 to Flo, leaving Eli and Flo $30 each to collect.

    Cy owes $30 and can pay either recipient. Eli has the lower member ID,
    so Tabacus suggests Cy pay Eli. Cy records that payment first.
    The remaining suggestions stay unchanged.
    """
    yield (
        expense("lunches")
        .costs(
            dollars(100),
            on=lunch_day,
            contributions={eli: dollars(30), flo: dollars(70)},
            split={ana: 1, bo: 2, cy: 3, dev: 4},
        )
        .recorded_by(eli, at=instant("2026-10-10 12:00Z"))
        .focus_on(cy)
    )
    yield expect(
        cy.owes(dollars(30)),
        eli.can_collect(dollars(30)),
        group.suggests(
            suggested_payment(ana, flo, dollars(10)),
            suggested_payment(bo, flo, dollars(20)),
            suggested_payment(cy, eli, dollars(30)),
            suggested_payment(dev, flo, dollars(40)),
        ),
    )

    yield cy.pays(eli, dollars(30), on=lunch_day, id="three-lunches").recorded_by(
        cy, at=instant("2026-10-10 12:30Z")
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(30), sender=cy, recipient=eli),
        cy.is_settled(),
        eli.is_settled(),
        group.suggests(
            suggested_payment(ana, flo, dollars(10)),
            suggested_payment(bo, flo, dollars(20)),
            suggested_payment(dev, flo, dollars(40)),
        ),
    )


@scenario(id="settlement.exact_match_loses_tie", start=lunch_club)
def case_exact_match_loses_tie() -> Steps:
    """Cy owes $30 and Flo can collect exactly $30.

    Eli can also collect $30 and has the lower member ID. Tabacus therefore
    suggests Cy pay Eli, even though paying Flo would save one payment.
    """
    yield (
        expense("lunches")
        .costs(
            dollars(100),
            on=lunch_day,
            contributions={eli: dollars(70), flo: dollars(30)},
            split={ana: 2, bo: 2, cy: 3, dev: 3},
        )
        .recorded_by(eli, at=instant("2026-10-10 12:00Z"))
        .focus_on(cy)
    )
    yield expect(
        cy.owes(dollars(30)),
        flo.can_collect(dollars(30)),
        group.suggests(
            suggested_payment(ana, flo, dollars(20)),
            suggested_payment(bo, eli, dollars(10)),
            suggested_payment(bo, flo, dollars(10)),
            suggested_payment(cy, eli, dollars(30)),
            suggested_payment(dev, eli, dollars(30)),
        ),
    )

    # Cy pays Flo instead. Each remaining buyer can now pay Eli in one go.
    yield cy.pays(flo, dollars(30), on=lunch_day, id="three-lunches").recorded_by(
        cy, at=instant("2026-10-10 12:30Z")
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(30), sender=cy, recipient=flo),
        cy.is_settled(),
        flo.is_settled(),
        group.suggests(
            suggested_payment(ana, eli, dollars(20)),
            suggested_payment(bo, eli, dollars(20)),
            suggested_payment(dev, eli, dollars(30)),
        ),
    )
