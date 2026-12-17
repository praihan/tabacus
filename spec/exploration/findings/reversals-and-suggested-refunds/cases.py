"""Observed return instructions after a settled duplicate expense is corrected to zero."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

ana, bo, cy, dev, eli, fay = (
    member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Fay"), 1)
)
weekend = circle("Outdoor supplies", members=(ana, bo, cy, dev, eli, fay))
friday, saturday, sunday = day("2026-12-11"), day("2026-12-12"), day("2026-12-13")
original, duplicate = expense("shop"), expense("extra-copy")
paid_at_shop = {dev: dollars(10), eli: dollars(20), fay: dollars(50)}
shares = {ana: 4, bo: 3, cy: 1}
outgoing = (
    transfer(ana, eli, dollars(20)),
    transfer(ana, fay, dollars(20)),
    transfer(bo, fay, dollars(30)),
    transfer(cy, dev, dollars(10)),
)
returns = (
    transfer(dev, bo, dollars(10)),
    transfer(eli, bo, dollars(20)),
    transfer(fay, ana, dollars(40)),
    transfer(fay, cy, dollars(10)),
)


def correct_duplicate() -> Steps:
    for bill, paid_day, at in (
        (original, friday, "2026-12-11"),
        (duplicate, saturday, "2026-12-12"),
    ):
        yield bill.charge(dollars(80), on=friday, paid_by=paid_at_shop, split=shares).recorded_by(
            eli, at=instant(f"{at} 12:00Z")
        )
        yield expect(group.suggests(*outgoing))
        for index, leg in enumerate(outgoing):
            yield leg.sender.pays(
                leg.recipient, leg.amount, on=paid_day, id=f"{bill.id}-{index}"
            ).recorded_by(leg.sender, at=instant(f"{at} 13:00Z"))
        yield expect(group.everyone_is_settled())
    yield duplicate.correct_charge(
        dollars(0), paid_by={m: dollars(0) for m in paid_at_shop}
    ).recorded_by(eli, at=instant("2026-12-13 09:00Z"))
    yield expect(
        original.has_contributions(paid_at_shop),
        original.has_shares({ana: dollars(40), bo: dollars(30), cy: dollars(10)}),
        duplicate.has_shares({m: dollars(0) for m in shares}),
    )
    for index, leg in enumerate(outgoing):
        yield expect(payment(f"{duplicate.id}-{index}").has_amount(leg.amount))
    yield expect(group.suggests(*returns))


@scenario(id="supplies.follow_return_suggestions", start=weekend)
def case_suggested_returns() -> Steps:
    """Dev received Cy's $10 but is asked to send Bo $10. The four suggested returns settle."""
    yield from correct_duplicate()
    for index, leg in enumerate(returns):
        yield leg.sender.pays(
            leg.recipient, leg.amount, on=sunday, id=f"return-{index}"
        ).recorded_by(leg.sender, at=instant("2026-12-13 12:00Z"))
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(4, after=payment("extra-copy-3")),
        group.has_payment_total(dollars(80), after=payment("extra-copy-3")),
    )


@scenario(id="supplies.reverse_actual_payments", start=weekend)
def case_reverse_actual_payments() -> Steps:
    """Returning each duplicate payment to its actual sender also settles in four transfers."""
    yield from correct_duplicate()
    for index, leg in enumerate(outgoing):
        edit = leg.recipient.pays(
            leg.sender, leg.amount, on=sunday, id=f"return-{index}"
        ).recorded_by(leg.recipient, at=instant("2026-12-13 12:00Z"))
        yield edit.focus_on(cy) if leg.sender == cy else edit
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(4, after=payment("extra-copy-3")),
        group.has_payment_total(dollars(80), after=payment("extra-copy-3")),
    )


@scenario(id="supplies.mix_bank_return_with_suggestions", start=weekend)
def case_mixed_returns() -> Steps:
    """If Dev returns Cy's actual transfer while Eli and Fay use the new plan, Cy must pay Bo $10."""
    yield from correct_duplicate()
    yield dev.pays(cy, dollars(10), on=sunday, id="bank-return").recorded_by(
        dev, at=instant("2026-12-13 12:00Z")
    )
    for index, leg in enumerate(returns[1:]):
        edit = leg.sender.pays(
            leg.recipient, leg.amount, on=sunday, id=f"return-{index}"
        ).recorded_by(leg.sender, at=instant("2026-12-13 12:01Z"))
        yield edit.focus_on(cy) if leg.recipient == cy else edit
    yield expect(
        cy.owes(dollars(10)),
        bo.can_collect(dollars(10)),
        group.suggests(transfer(cy, bo, dollars(10))),
        group.has_payment_count(4, after=payment("extra-copy-3")),
        group.has_payment_total(dollars(80), after=payment("extra-copy-3")),
    )


@scenario(id="supplies.refresh_after_bank_return", start=weekend)
def case_refresh_after_return() -> Steps:
    """After Dev records the bank return to Cy, the refreshed plan sends the rest back to their senders."""
    yield from correct_duplicate()
    yield dev.pays(cy, dollars(10), on=sunday, id="bank-return").recorded_by(
        dev, at=instant("2026-12-13 12:00Z")
    )
    yield expect(
        group.suggests(
            transfer(eli, ana, dollars(20)),
            transfer(fay, ana, dollars(20)),
            transfer(fay, bo, dollars(30)),
        )
    )
