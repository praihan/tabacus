"""Observed payments when a bank instruction outlasts a partial-payment tie."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)
from casebook.declaration.vocabulary import Member, RecordedAction

ana, bo, cy, dev = (member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
club = circle("Concert tickets", members=(ana, bo, cy, dev))
friday, saturday = day("2026-12-11"), day("2026-12-12")


def friday_entries(cy: Member, dev: Member) -> Steps:
    yield dev.pays_for("ana-ticket", dollars(100), on=friday, split={ana: 1}).recorded_by(
        dev, at=instant("2026-12-11 12:00Z")
    )
    yield cy.pays_for("bo-tickets", dollars(200), on=friday, split={bo: 1}).recorded_by(
        cy, at=instant("2026-12-11 12:05Z")
    )
    yield expect(group.suggests(transfer(ana, dev, dollars(100)), transfer(bo, cy, dollars(200))))
    yield bo.pays(cy, dollars(100), on=friday, id="first-half").recorded_by(
        bo, at=instant("2026-12-11 18:00Z")
    )


def friday_payments() -> Steps:
    yield from friday_entries(cy, dev)
    yield expect(group.suggests(transfer(ana, cy, dollars(100)), transfer(bo, dev, dollars(100))))


def bank_transfer() -> RecordedAction:
    return bo.pays(cy, dollars(100), on=saturday, id="second-half").recorded_by(
        bo, at=instant("2026-12-12 18:00Z")
    )


@scenario(id="tickets.scheduled_and_refreshed", start=club)
def case_scheduled_and_refreshed() -> Steps:
    """Ana pays Cy and Bo's scheduled transfer leaves Cy forwarding $100 to Dev."""
    yield from friday_payments()
    yield (
        ana.pays(cy, dollars(100), on=saturday, id="ana-ticket")
        .recorded_by(ana, at=instant("2026-12-12 12:00Z"))
        .with_note("Ana pays Cy while Bo’s second payment is still scheduled.")
    )
    yield expect(group.suggests(transfer(bo, dev, dollars(100))))
    yield bank_transfer().focus_on(cy, note="Bo’s bank payment leaves Cy owing Dev $100.")
    yield expect(
        payment("first-half").has_amount(dollars(100)),
        group.suggests(transfer(cy, dev, dollars(100))),
        cy.owes(dollars(100)),
    )
    yield cy.pays(dev, dollars(100), on=saturday, id="forward").recorded_by(
        cy, at=instant("2026-12-12 19:00Z")
    )
    yield expect(
        group.everyone_is_settled(), group.has_payment_total(dollars(100), sender=cy, recipient=dev)
    )


@scenario(id="tickets.keep_scheduled_recipient", start=club)
def case_original_recipients() -> Steps:
    """Keeping both original recipients settles the group with the scheduled transfer."""
    yield from friday_payments()
    yield (
        ana.pays(dev, dollars(100), on=saturday, id="ana-ticket")
        .recorded_by(ana, at=instant("2026-12-12 12:00Z"))
        .with_note("Ana pays Dev while Bo’s second payment is still scheduled.")
    )
    yield expect(group.suggests(transfer(bo, cy, dollars(100))))
    yield bank_transfer().focus_on(cy, note="The same scheduled transfer now settles everyone.")
    yield expect(group.everyone_is_settled(), group.has_payment_count(0, sender=cy))


@scenario(id="tickets.bank_record_before_refresh", start=club)
def case_bank_record_first() -> Steps:
    """Once the scheduled transfer is recorded, Ana is asked to pay Dev."""
    yield from friday_payments()
    yield bank_transfer()
    yield expect(group.suggests(transfer(ana, dev, dollars(100))))
    yield ana.pays(dev, dollars(100), on=saturday, id="ana-ticket").recorded_by(
        ana, at=instant("2026-12-12 19:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="tickets.both_use_refreshed_plan", start=club)
def case_both_use_refreshed_plan() -> Steps:
    """If Bo can redirect his last $100 to Dev, the refreshed instructions also settle."""
    yield from friday_payments()
    yield ana.pays(cy, dollars(100), on=saturday, id="ana-ticket").recorded_by(
        ana, at=instant("2026-12-12 12:00Z")
    )
    yield bo.pays(dev, dollars(100), on=saturday, id="second-half").recorded_by(
        bo, at=instant("2026-12-12 18:00Z")
    )
    yield expect(group.everyone_is_settled())


cy_later, dev_earlier = member("Cy", id=4), member("Dev", id=3)


@scenario(
    id="tickets.scheduled_other_member_order",
    start=circle("Concert tickets", members=(ana, bo, cy_later, dev_earlier)),
)
def case_other_member_order() -> Steps:
    """With the creditor IDs exchanged, Friday's half payment keeps both recipients."""
    yield from friday_entries(cy_later, dev_earlier)
    yield expect(
        group.suggests(
            transfer(ana, dev_earlier, dollars(100)), transfer(bo, cy_later, dollars(100))
        )
    )
