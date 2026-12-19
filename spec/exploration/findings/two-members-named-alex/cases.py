"""A payment between two different members named Alex is a real transfer."""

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
    scenario,
    transfer,
)

maya = member("Maya", id=1)
alex_2, alex_6 = member("Alex", id=2), member("Alex", id=6)
club = circle("Workshop", members=(maya, alex_2, alex_6))
saturday = day("2026-12-12")
kit = expense("kit")
price = dollars(60)


def correct_payer() -> Steps:
    """Maya sees that Alex 6 paid for her kit and corrects the payer."""
    yield alex_2.pays_for(kit.id, price, on=saturday, split={maya: 1}).recorded_by(
        maya, at=instant("2026-12-12 11:00Z")
    )
    yield expect(
        kit.has_contributions({alex_2: price}),
        maya.owes(price),
        alex_2.can_collect(price),
        alex_6.is_settled(),
        group.suggests(transfer(maya, alex_2, price)),
    )
    yield (
        kit.correct_charge(price, paid_by=alex_6)
        .recorded_by(maya, at=instant("2026-12-12 12:00Z"))
        .focus_on(maya, note="The payer changes from Alex with ID 2 to Alex with ID 6.")
    )
    yield expect(
        kit.has_contributions({alex_6: price}),
        maya.owes(price),
        alex_2.is_settled(),
        alex_6.can_collect(price),
        group.suggests(transfer(maya, alex_6, price)),
    )


@scenario(id="kit.old_recipient", start=club)
def case_old_recipient() -> Steps:
    """Maya pays Alex 2. Alex 2 now owes Alex 6 the full $60."""
    yield from correct_payer()
    yield (
        maya.pays(alex_2, price, on=saturday, id="cash")
        .recorded_by(maya, at=instant("2026-12-12 13:00Z"))
        .with_note("The $60 went to Alex 2.")
    )
    yield expect(
        maya.is_settled(),
        alex_2.owes(price),
        alex_6.can_collect(price),
        group.has_payment_total(price, sender=maya, recipient=alex_2),
        group.has_payment_count(0, recipient=alex_6),
        group.suggests(transfer(alex_2, alex_6, price)),
    )
    yield (
        alex_2.pays(alex_6, price, on=saturday, id="forward")
        .recorded_by(alex_6, at=instant("2026-12-12 14:00Z"))
        .with_note("Alex 6 receives the money from Alex 2.")
    )
    yield expect(
        group.has_payment_total(price, sender=alex_2, recipient=alex_6),
        group.has_payment_count(2),
        group.has_payment_total(dollars(120)),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="kit.corrected_recipient", start=club)
def case_corrected_recipient() -> Steps:
    """Maya pays Alex 6. One $60 transfer settles everyone."""
    yield from correct_payer()
    yield (
        maya.pays(alex_6, price, on=saturday, id="cash")
        .recorded_by(maya, at=instant("2026-12-12 13:00Z"))
        .with_note("The $60 went to Alex 6.")
    )
    yield expect(
        group.has_payment_total(price, sender=maya, recipient=alex_6),
        group.has_payment_count(0, recipient=alex_2),
        group.has_payment_count(1),
        group.has_payment_total(price),
        group.everyone_is_settled(),
        group.suggests(),
    )
