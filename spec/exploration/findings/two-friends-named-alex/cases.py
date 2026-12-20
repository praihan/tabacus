"""The same two $90 deposits come from one or both friends called Alex."""

from casebook import (
    Member,
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    group,
    instant,
    member,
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
