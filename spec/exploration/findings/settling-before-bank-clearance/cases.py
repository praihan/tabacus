"""Compare confirmed cash with instructions conditional on an oversized scheduled transfer."""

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
from casebook.declaration.vocabulary import Member, RecordedAction

ana, bo, cy, dev = (member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
rail = circle("Rail tickets", members=(ana, bo, cy, dev))
friday, saturday = day("2026-12-11"), day("2026-12-12")
ticket = expense("bo-ticket")


def corrected(ana_cost: int) -> Steps:
    yield cy.pays_for(ticket.id, dollars(100), on=friday, split={bo: 1}).recorded_by(
        cy, at=instant("2026-12-11 12:00Z")
    )
    yield dev.pays_for("ana-ticket", dollars(ana_cost), on=friday, split={ana: 1}).recorded_by(
        dev, at=instant("2026-12-11 12:05Z")
    )
    yield ticket.correct_charge(dollars(60)).recorded_by(cy, at=instant("2026-12-12 09:00Z"))
    yield expect(
        ticket.has_contributions({cy: dollars(60)}),
        ticket.has_shares({bo: dollars(60)}),
        group.suggests(transfer(ana, dev, dollars(ana_cost)), transfer(bo, cy, dollars(60))),
    )


def send(sender: Member, recipient: Member, amount: int, key: str, h: int) -> RecordedAction:
    return sender.pays(recipient, dollars(amount), on=saturday, id=key).recorded_by(
        sender, at=instant(f"2026-12-12 {h:02}:00Z")
    )


@scenario(id="rail.wait_to_return_actual_excess", start=rail)
def case_confirmed() -> Steps:
    """After $100 actually arrives for the $60 ticket, Cy can send Bo $40."""
    yield from corrected(100)
    yield send(bo, cy, 100, "bank", 10)
    yield expect(group.suggests(transfer(ana, dev, dollars(100)), transfer(cy, bo, dollars(40))))
    yield send(ana, dev, 100, "ana", 11)
    yield send(cy, bo, 40, "return", 12)
    yield expect(
        payment("bank").has_amount(dollars(100)),
        group.everyone_is_settled(),
    )


@scenario(id="rail.canceled_bank_payment", start=rail)
def case_cancel() -> Steps:
    """Ana can pay Dev now. If Bo's bank cancels, he still owes Cy exactly $60."""
    yield from corrected(100)
    yield send(ana, dev, 100, "ana", 10)
    yield expect(group.suggests(transfer(bo, cy, dollars(60))))
    yield send(bo, cy, 60, "confirmed", 12)
    yield expect(group.everyone_is_settled())


@scenario(id="rail.two_cross_payments_after_confirmation", start=rail)
def case_confirmed_at_tie() -> Steps:
    """With a $40 second ticket, the cleared bank transfer sends Ana to Bo and Cy to Dev."""
    yield from corrected(40)
    yield send(bo, cy, 100, "bank", 10).focus_on(bo)
    yield expect(
        group.suggests(transfer(ana, bo, dollars(40)), transfer(cy, dev, dollars(40))),
        bo.can_collect(dollars(40)),
    )
    yield send(ana, bo, 40, "ana", 11)
    yield send(cy, dev, 40, "cy", 12)
    yield expect(group.everyone_is_settled())


@scenario(id="rail.act_on_conditional_transfers_before_bank", start=rail)
def case_acted_too_early() -> Steps:
    """If the bank cancels, two premature $40 payments leave Bo owing Cy $100."""
    yield from corrected(40)
    yield send(ana, bo, 40, "ana", 10)
    yield send(cy, dev, 40, "cy", 11).focus_on(bo)
    yield expect(
        group.suggests(transfer(bo, cy, dollars(100))),
        ana.is_settled(),
        dev.is_settled(),
        bo.owes(dollars(100)),
        cy.can_collect(dollars(100)),
    )
    yield send(bo, cy, 100, "settle", 12)
    yield expect(group.everyone_is_settled())


@scenario(id="rail.two_individually_covered_bank_instructions", start=rail)
def case_two_banks_one_recipient() -> Steps:
    """Two $60 bank transfers each fit Cy's $100 claim alone; together they leave Cy forwarding $20."""
    booking = expense("outing")
    split = {ana: 1, bo: 1}
    yield cy.pays_for(booking.id, dollars(120), on=friday, split=split).recorded_by(
        cy, at=instant("2026-12-11 12:00Z")
    )
    yield booking.correct_charge(dollars(100)).recorded_by(cy, at=instant("2026-12-12 09:00Z"))
    yield dev.pays_for("fee", dollars(20), on=friday, split=split).recorded_by(
        dev, at=instant("2026-12-12 09:05Z")
    )
    yield expect(
        cy.can_collect(dollars(100)),
        dev.can_collect(dollars(20)),
        ana.owes(dollars(60)),
        bo.owes(dollars(60)),
    )
    yield send(ana, cy, 60, "first-bank", 10)
    yield expect(group.suggests(transfer(bo, cy, dollars(40)), transfer(bo, dev, dollars(20))))
    yield send(bo, cy, 60, "second-bank", 11)
    yield expect(group.suggests(transfer(cy, dev, dollars(20))))
    yield send(cy, dev, 20, "forward", 12)
    yield expect(group.everyone_is_settled())
