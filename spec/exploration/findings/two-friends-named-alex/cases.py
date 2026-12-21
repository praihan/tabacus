"""Two $90 payments can come from or go to friends with the same name."""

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

lee = member("Lee", id=1)
alex2 = member("Alex", id=2)
alex3 = member("Alex", id=3)
club = circle("Theater", members=(lee, alex2, alex3))
saturday = day("2026-11-14")
ticket = dollars(90)


def deposits(other_sender: Member) -> Steps:
    """Lee has two $90 receipts and knows who sent each one."""
    yield lee.pays_for(
        "tickets", dollars(180), on=saturday, split=equal_shares(alex2, alex3)
    ).recorded_by(lee, at=instant("2026-11-14 10:00Z"))
    yield expect(group.suggests(transfer(alex2, lee, ticket), transfer(alex3, lee, ticket)))
    yield alex2.pays(lee, ticket, on=saturday, id="morning").recorded_by(
        lee, at=instant("2026-11-14 11:00Z")
    )
    yield expect(
        alex2.is_settled(),
        alex3.owes(ticket),
        lee.can_collect(ticket),
        group.suggests(transfer(alex3, lee, ticket)),
    )
    yield (
        other_sender.pays(lee, ticket, on=saturday, id="afternoon")
        .recorded_by(lee, at=instant("2026-11-14 14:00Z"))
        .focus_on(alex3)
    )
    yield expect(
        lee.is_settled(),
        group.has_payment_count(2),
        group.has_payment_total(dollars(180), recipient=lee),
    )


@scenario(id="tickets.both", start=club)
def case_both() -> Steps:
    """Each Alex sends Lee $90. Everyone settles."""
    yield from deposits(alex3)
    yield expect(
        group.has_payment_total(ticket, sender=alex2),
        group.has_payment_total(ticket, sender=alex3),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="tickets.advance", start=club)
def case_advance() -> Steps:
    """One Alex sends Lee both payments. The other now owes that Alex $90."""
    yield from deposits(alex2)
    yield expect(
        group.has_payment_total(dollars(180), sender=alex2),
        group.has_payment_count(0, sender=alex3),
        alex2.can_collect(ticket),
        alex3.owes(ticket),
        group.suggests(transfer(alex3, alex2, ticket)),
    )
    yield alex3.pays(alex2, ticket, on=saturday, id="repay").recorded_by(
        lee, at=instant("2026-11-14 15:00Z")
    )
    yield expect(
        group.has_payment_count(3),
        group.has_payment_total(dollars(270)),
        group.has_payment_total(ticket, sender=alex3, recipient=alex2),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="tickets.two_recipients", start=club)
def case_two_recipients() -> Steps:
    """Lee pays Alex with ID 3 first. Only Alex with ID 2 still has $90 to collect.

    Each Alex paid for one of Lee's two tickets. Each records the
    reimbursement they received.
    """
    purchase = (
        expense("tickets")
        .charge(dollars(180), on=saturday, paid_by={alex2: ticket, alex3: ticket}, split={lee: 1})
        .recorded_by(alex2, at=instant("2026-11-14 10:00Z"))
    )
    yield purchase
    yield expect(
        lee.owes(dollars(180)),
        group.suggests(transfer(lee, alex2, ticket), transfer(lee, alex3, ticket)),
    )

    morning = lee.pays(alex3, ticket, on=saturday, id="morning").recorded_by(
        alex3, at=instant("2026-11-14 11:00Z")
    )
    yield morning.focus_on(alex3, note="Alex with ID 3 received and recorded the first payment.")
    yield expect(
        alex3.is_settled(),
        alex2.can_collect(ticket),
        lee.owes(ticket),
        payment("morning").was_recorded_by(alex3),
        group.suggests(transfer(lee, alex2, ticket)),
    )

    afternoon = lee.pays(alex2, ticket, on=saturday, id="afternoon").recorded_by(
        alex2, at=instant("2026-11-14 14:00Z")
    )
    yield afternoon
    yield expect(
        group.has_history(purchase, morning, afternoon),
        group.has_payment_count(2),
        group.has_payment_total(ticket, recipient=alex2),
        group.has_payment_total(ticket, recipient=alex3),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="tickets.cardholder_correction", start=club)
def case_cardholder_correction() -> Steps:
    """Correcting the payer leaves Alex with ID 2 owing Alex with ID 3 the $90 Lee sent.

    Lee bought two tickets. Lee paid for one at the box office
    and reimbursed the friend listed for the other one.
    """
    tickets = expense("tickets")
    cards = {lee: ticket, alex2: ticket}
    booked = tickets.charge(dollars(180), on=saturday, paid_by=cards, split={lee: 1}).recorded_by(
        lee, at=instant("2026-11-14 10:00Z")
    )
    yield booked
    yield expect(
        tickets.has_contributions(cards),
        tickets.has_shares({lee: dollars(180)}),
        alex3.is_settled(),
        group.suggests(transfer(lee, alex2, ticket)),
    )
    sent = lee.pays(alex2, ticket, on=saturday, id="ticket").recorded_by(
        lee, at=instant("2026-11-14 11:00Z")
    )
    yield sent
    reimbursement = expect(
        group.has_payment_count(1),
        group.has_payment_total(ticket, sender=lee, recipient=alex2),
    )
    yield reimbursement
    yield expect(group.everyone_is_settled(), group.suggests())

    actual = {lee: ticket, alex3: ticket}
    correction = tickets.correct_charge(dollars(180), paid_by=actual).recorded_by(
        alex3, at=instant("2026-11-14 12:00Z")
    )
    yield correction.focus_on(alex3, note="Alex with ID 3 brings the card slip.")
    yield reimbursement
    yield expect(
        group.has_history(booked, sent, correction),
        tickets.has_contributions(actual),
        tickets.has_shares({lee: dollars(180)}),
        lee.is_settled(),
        alex2.owes(ticket),
        alex3.can_collect(ticket),
        group.suggests(transfer(alex2, alex3, ticket)),
    )
