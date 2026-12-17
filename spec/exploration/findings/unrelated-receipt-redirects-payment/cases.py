"""Observed settlement instructions after correcting only the rental's merchant contributions."""

from casebook import (
    ActionStep,
    Steps,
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

ana, bo, cy, dev = (member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
weekend = circle("Ski weekend", members=(ana, bo, cy, dev))
saturday, sunday = day("2026-12-12"), day("2026-12-13")
lift_pass, rental = expense("pass"), expense("rental")


rental_shares = {bo: cents(9999), cy: cents(9999)}


def pass_and_rental(pass_cents: int) -> Steps:
    yield cy.pays_for(lift_pass.id, cents(pass_cents), on=saturday, split={ana: 1}).recorded_by(
        cy, at=instant("2026-12-12 09:00Z")
    )
    yield rental.charge(
        cents(19998),
        on=saturday,
        paid_by={cy: cents(9999), dev: cents(9999)},
        split=equal_shares(bo, cy),
    ).recorded_by(dev, at=instant("2026-12-12 10:00Z"))
    yield expect(
        rental.has_shares(rental_shares),
        group.suggests(transfer(ana, cy, cents(pass_cents)), transfer(bo, dev, cents(9999))),
    )


def correct_rental(pass_cents: int) -> ActionStep:
    corrected = {cy: cents(9998), dev: dollars(100)}
    action = rental.correct_charge(cents(19998), paid_by=corrected).recorded_by(
        dev, at=instant("2026-12-13 10:00Z")
    )
    return action.expect(
        rental.has_contributions(corrected),
        rental.has_shares(rental_shares),
        lift_pass.has_shares({ana: cents(pass_cents)}),
        ana.owes(cents(pass_cents)),
    )


@scenario(id="rental.one_cent_redirects_nonparticipant", start=weekend)
def case_full_switch() -> Steps:
    """The corrected rental sends Ana's whole $100 pass payment from Cy to Dev."""
    yield from pass_and_rental(10_000)
    yield correct_rental(10_000).focus_on(ana)
    yield expect(group.suggests(transfer(ana, dev, dollars(100)), transfer(bo, cy, cents(9999))))


@scenario(id="rental.old_recipients_leave_one_cent", start=weekend)
def case_both_original_recipients() -> Steps:
    """If both senders keep their original recipients, Cy can finish by sending Dev one cent."""
    yield from pass_and_rental(10_000)
    yield correct_rental(10_000)
    yield ana.pays(cy, dollars(100), on=sunday, id="pass-paid").recorded_by(
        ana, at=instant("2026-12-13 11:00Z")
    )
    yield bo.pays(dev, cents(9999), on=sunday, id="rental-paid").recorded_by(
        bo, at=instant("2026-12-13 11:01Z")
    )
    yield expect(group.suggests(transfer(cy, dev, cents(1))))
    yield cy.pays(dev, cents(1), on=sunday, id="penny").recorded_by(
        cy, at=instant("2026-12-13 12:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="rental.lower_pass_redirects_one_cent", start=weekend)
def case_cheaper_pass() -> Steps:
    """With a $99.98 pass, only one cent of Ana's payment changes recipient."""
    yield from pass_and_rental(9998)
    yield correct_rental(9998).focus_on(ana)
    yield expect(
        group.suggests(
            transfer(ana, cy, cents(9997)),
            transfer(ana, dev, cents(1)),
            transfer(bo, dev, cents(9999)),
        )
    )


eli = member("Eli", id=5)
outing = circle("Weekend outing", members=(ana, bo, cy, dev, eli))
friday = day("2026-12-11")


def separate_meal() -> Steps:
    for name, payer, participant, price in (
        ("lunch", cy, ana, 10),
        ("admission", dev, ana, 20),
        ("ticket", eli, bo, 30),
    ):
        yield payer.pays_for(name, dollars(price), on=friday, split={participant: 1}).recorded_by(
            payer, at=instant("2026-12-11 12:00Z")
        )
    meal = expense("restaurant")
    halves = {cy: dollars(18), eli: dollars(18)}
    yield meal.charge(
        dollars(36), on=friday, paid_by=halves, split=equal_shares(cy, eli)
    ).recorded_by(eli, at=instant("2026-12-11 18:00Z"))
    yield expect(
        group.suggests(
            transfer(ana, cy, dollars(10)),
            transfer(ana, dev, dollars(20)),
            transfer(bo, eli, dollars(30)),
        )
    )
    yield meal.correct_charge(dollars(36), paid_by={cy: cents(1801), eli: cents(1799)}).recorded_by(
        eli, at=instant("2026-12-12 10:00Z")
    )
    yield expect(
        meal.has_shares(halves),
        dev.can_collect(dollars(20)),
        group.suggests(
            transfer(ana, cy, cents(1)),
            transfer(ana, eli, cents(2999)),
            transfer(bo, cy, dollars(10)),
            transfer(bo, dev, dollars(20)),
        ),
    )


def anas_bank_payments() -> Steps:
    for person, price in ((cy, 10), (dev, 20)):
        yield ana.pays(person, dollars(price), on=saturday, id=f"bank-{person.name}").recorded_by(
            ana, at=instant("2026-12-12 12:00Z")
        )


@scenario(id="meal.uninvolved_creditor_must_forward", start=outing)
def case_uninvolved_creditor() -> Steps:
    """Dev has no share in the meal. Two $20 receipts leave him forwarding $20."""
    yield from separate_meal()
    for person, price in ((cy, 10), (dev, 20)):
        yield bo.pays(person, dollars(price), on=saturday, id=f"bo-{person.name}").recorded_by(
            bo, at=instant("2026-12-12 11:00Z")
        )
    yield from anas_bank_payments()
    yield expect(
        ana.is_settled(),
        bo.is_settled(),
        group.suggests(transfer(cy, eli, cents(999)), transfer(dev, eli, dollars(20))),
    )


@scenario(id="meal.scheduled_transfers_before_refresh", start=outing)
def case_wait_for_recording() -> Steps:
    """After Ana records both transfers, Bo can settle with $29.99 to Eli and one cent to Cy."""
    yield from separate_meal()
    yield from anas_bank_payments()
    yield expect(group.suggests(transfer(bo, cy, cents(1)), transfer(bo, eli, cents(2999))))
    for person, amount in ((cy, cents(1)), (eli, cents(2999))):
        yield bo.pays(person, amount, on=saturday, id=f"bo-{person.name}").recorded_by(
            bo, at=instant("2026-12-12 13:00Z")
        )
    yield expect(group.everyone_is_settled())
