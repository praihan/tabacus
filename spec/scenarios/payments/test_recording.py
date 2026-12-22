"""Any member can record a payment. Each payment has its own ID in the group.

Related design

- [Recording payments](../../design/payments.md#recording)
- [Debt forgiveness](../../design/payments.md#debt-forgiveness)
- [Future payment dates](../../design/payments.md#future-payment-dates)
- [Duplicates](../../design/payments.md#duplicates)
- [Edit history](../../design/ledger.md#history)
"""

from casebook import (
    PaymentKind,
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    group,
    instant,
    member,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.recipient_records_rent", start=september_rent_due)
def case_recipient_records_rent() -> Steps:
    """Maya can record the rent payment she received from Jo."""
    yield expect(jo.owes(dollars(400)))

    rent_payment = payment("jo-paid-september-rent")
    paid_on = day("2026-09-29")
    recorded_at = instant("2026-10-01 17:00Z")
    yield jo.pays(maya, dollars(400), on=paid_on, id=rent_payment.id).recorded_by(
        maya, at=recorded_at
    )

    yield expect(
        jo.is_settled(),
        maya.is_settled(),
        group.suggests(),
        rent_payment.is_dated(paid_on),
        rent_payment.was_recorded_by(maya, at=recorded_at),
    )


@scenario(id="payments.rent_across_midnight", start=circle("Flat", members=(maya, jo)))
def case_rent_across_midnight() -> Steps:
    """Jo's October 1 payment clears $400 of rent while it is still September 30 for Maya.

    Jo sends her half just after midnight at UTC+09. Maya records the
    transfer at 08:15 at UTC−07, using Jo's payment date.
    """
    rent = maya.pays_for(
        "rent", dollars(800), on=day("2026-09-28"), split=equal_weights(maya, jo)
    ).recorded_by(maya, at=instant("2026-09-28 18:00Z"))
    yield rent
    yield expect(
        jo.owes(dollars(400)),
        maya.can_collect(dollars(400)),
        group.suggests(suggested_payment(jo, maya, dollars(400))),
    )

    receipt = payment("rent-paid")
    paid_on = day("2026-10-01")
    entry = jo.pays(maya, dollars(400), on=paid_on, id=receipt.id).recorded_by(
        maya, at=instant("2026-09-30 08:15-07:00")
    )
    yield entry.focus_on(jo)
    yield expect(
        receipt.is_dated(paid_on),
        receipt.was_recorded_by(maya, at=instant("2026-09-30 15:15Z")),
        group.has_history(rent, entry),
        group.has_payment_count(1),
        group.has_payment_total(dollars(400), sender=jo, recipient=maya),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="payments.friday_cash_entered_last", start=circle("Home", members=(maya, jo)))
def case_friday_cash_entered_last() -> Steps:
    """Friday's $35 cash payment clears the balance on Monday, after Sunday's $65 transfer.

    Jo paid Maya in two installments for a bicycle. Maya recorded the
    bank transfer on Sunday. The cash was still missing from the ledger.
    """
    bike = maya.pays_for("bike", dollars(100), on=day("2026-11-05"), split={jo: 1}).recorded_by(
        maya, at=instant("2026-11-05 16:00Z")
    )
    yield bike

    friday, sunday = day("2026-11-06"), day("2026-11-08")
    bank, cash = payment("bank"), payment("cash")
    recorded_sunday = instant("2026-11-08 14:00Z")
    recorded_monday = instant("2026-11-09 10:00Z")
    transfer_entry = jo.pays(maya, dollars(65), on=sunday, id=bank.id).recorded_by(
        maya, at=recorded_sunday
    )
    yield transfer_entry
    yield expect(
        group.has_history(bike, transfer_entry),
        jo.owes(dollars(35)),
        maya.can_collect(dollars(35)),
        group.suggests(suggested_payment(jo, maya, dollars(35))),
    )

    cash_entry = jo.pays(maya, dollars(35), on=friday, id=cash.id).recorded_by(
        jo, at=recorded_monday
    )
    yield cash_entry.focus_on(jo)
    yield expect(
        group.has_history(bike, transfer_entry, cash_entry),
        bank.is_dated(sunday),
        bank.was_recorded_by(maya, at=recorded_sunday),
        cash.is_dated(friday),
        cash.was_recorded_by(jo, at=recorded_monday),
        group.has_payment_count(2),
        group.has_payment_total(dollars(100)),
        group.has_payment_total(dollars(35), recorded_after=bank),
        group.everyone_is_settled(),
        group.suggests(),
    )


lin, ari, pat = member("Lin", id=1), member("Ari", id=2), member("Pat", id=3)


@scenario(
    id="payments.recording.third_member_records_transfer",
    start=circle("Club", members=(lin, ari, pat)),
)
def case_third_member_records_transfer() -> Steps:
    """A member can record a payment between two other members.

    Lin sends $10 to Ari for a ticket. Pat records the payment and stays settled.
    """
    ticket_payment = payment("ticket-payment")
    yield ari.pays_for("ticket", dollars(18), on=day("2026-05-01"), split={lin: 1}).recorded_by(
        ari, at=instant("2026-05-01 13:00Z")
    )
    yield expect(lin.owes(dollars(18)))

    yield lin.pays(ari, dollars(10), on=day("2026-05-01"), id=ticket_payment.id).recorded_by(
        pat, at=instant("2026-05-01 14:00Z")
    )
    yield expect(
        ticket_payment.was_recorded_by(pat),
        lin.owes(dollars(8)),
        ari.can_collect(dollars(8)),
        pat.is_settled(),
    )


@scenario(
    id="payments.third_member_records_forgiveness", start=circle("Club", members=(lin, ari, pat))
)
def case_third_member_records_forgiveness() -> Steps:
    """Ari forgives $5 of Lin's debt on Friday. Pat records it on Monday."""
    ticket = ari.pays_for("ticket", dollars(18), on=day("2026-05-01"), split={lin: 1}).recorded_by(
        ari, at=instant("2026-05-01 13:00Z")
    )
    yield ticket
    yield expect(lin.owes(dollars(18)), ari.can_collect(dollars(18)))

    gift = payment("gift")
    friday, monday = day("2026-05-01"), instant("2026-05-04 09:00Z")
    entry = ari.forgives(lin, dollars(5), on=friday, id=gift.id).recorded_by(pat, at=monday)
    yield entry.focus_on(lin)
    yield expect(
        gift.has_kind(PaymentKind.FORGIVENESS),
        gift.is_dated(friday),
        gift.was_recorded_by(pat, at=monday),
        group.has_history(ticket, entry),
        group.has_payment_total(dollars(5), sender=lin, recipient=ari),
        lin.owes(dollars(13)),
        ari.can_collect(dollars(13)),
        pat.is_settled(),
    )


@scenario(id="payments.two_identical_amounts", start=circle("Home", members=(maya, jo)))
def case_two_twenty_dollar_payments() -> Steps:
    """Jo sends $20 twice. A retry of the first entry leaves the second $20 due.

    The first ID stays in use even if Maya swaps the parties or
    changes the amount or date. The second transfer needs its own ID.
    """
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    ticket = maya.pays_for("ticket", dollars(40), on=saturday, split={jo: 1}).recorded_by(
        maya, at=noon
    )
    yield ticket

    first = jo.pays(maya, dollars(20), on=saturday, id="first").recorded_by(jo, at=noon)
    yield first
    duplicate = "Duplicate payment ID in this circle."
    yield first.expect_rejection(because=duplicate)
    for retry in (
        maya.pays(jo, dollars(20), on=saturday, id="first"),
        jo.pays(maya, dollars(25), on=saturday, id="first"),
        jo.pays(maya, dollars(20), on=day("2026-11-06"), id="first"),
    ):
        yield retry.recorded_by(maya, at=noon).expect_rejection(because=duplicate)
    yield expect(
        group.has_history(ticket, first),
        jo.owes(dollars(20)),
    )

    second = jo.pays(maya, dollars(20), on=saturday, id="second").recorded_by(
        jo, at=instant("2026-11-07 18:00Z")
    )
    yield second
    yield expect(
        group.has_history(ticket, first, second),
        group.everyone_is_settled(),
    )

    # A delayed retry of the first payment arrives after the second one.
    yield first.expect_rejection(because=duplicate)
    yield expect(
        group.has_history(ticket, first, second),
        group.has_payment_count(2),
        group.has_payment_total(dollars(40), sender=jo, recipient=maya),
        group.everyone_is_settled(),
        group.suggests(),
    )
