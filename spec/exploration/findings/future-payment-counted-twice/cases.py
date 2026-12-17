"""Observed effect of submitting a completed-payment record with a future bank date."""

from casebook import (
    ActionStep,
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

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Home", members=(maya, jo))
shelf = expense("shelf")
due = transfer(jo, maya, dollars(80))
intended_day = day("2026-12-19")
scheduled_at = instant("2026-12-12 12:00Z")
confirmation_at = instant("2026-12-19 12:00Z")
bank = jo.pays(maya, dollars(80), on=intended_day, id="bank")


def buy_shelf() -> ActionStep:
    action = maya.pays_for(
        shelf.id, dollars(160), on=day("2026-12-11"), split=equal_shares(maya, jo)
    ).recorded_by(maya, at=instant("2026-12-11 17:00Z"))
    return action.expect(
        shelf.has_shares({maya: dollars(80), jo: dollars(80)}), group.suggests(due)
    )


def enter_before_transfer() -> ActionStep:
    action = bank.recorded_by(jo, at=scheduled_at)
    return action.expect(
        payment("bank").was_paid_on(intended_day),
        payment("bank").was_recorded_by(jo, at=scheduled_at),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="payments.future_date_counts_at_entry", start=home)
def case_week_early() -> Steps:
    """An $80 entry dated next Saturday clears Jo's debt this Saturday."""
    yield buy_shelf()
    yield enter_before_transfer()


@scenario(id="payments.bank_confirmation_entered_again", start=home)
def case_confirmation() -> Steps:
    """Entering the later bank confirmation separately makes Maya appear to owe Jo $80."""
    yield buy_shelf()
    yield enter_before_transfer()
    yield expect(
        group.rejects(
            bank.recorded_by(maya, at=confirmation_at),
            because="Duplicate payment ID in this circle.",
        )
    )
    yield expect(group.everyone_is_settled())
    yield (
        jo.pays(maya, dollars(80), on=intended_day, id="confirmed")
        .recorded_by(maya, at=confirmation_at)
        .focus_on(jo, note="The confirmation counts the same bank transfer a second time.")
    )
    yield expect(
        group.suggests(transfer(maya, jo, dollars(80))),
        maya.owes(dollars(80)),
        group.has_payment_count(2, sender=jo, recipient=maya),
        group.has_payment_total(dollars(160), sender=jo, recipient=maya),
    )


@scenario(id="payments.record_only_when_received", start=home)
def case_wait_for_bank() -> Steps:
    """Recording the $80 only once it arrives settles the right amount."""
    yield buy_shelf()
    yield bank.recorded_by(maya, at=confirmation_at).focus_on(
        jo, note="Recording the payment only on confirmation counts it once."
    )
    yield expect(
        payment("bank").was_recorded_by(maya, at=confirmation_at),
        group.everyone_is_settled(),
        group.has_payment_count(1, sender=jo, recipient=maya),
        group.has_payment_total(dollars(80), sender=jo, recipient=maya),
    )


@scenario(id="payments.local_day_ahead_of_utc", start=home)
def case_local_midnight() -> Steps:
    """A completed Monday morning payment can have a Sunday UTC recording instant."""
    yield buy_shelf()
    local_day = day("2026-12-14")
    local_morning = instant("2026-12-14 09:00+13:00")
    yield jo.pays(maya, dollars(80), on=local_day, id="local").recorded_by(maya, at=local_morning)
    yield expect(
        payment("local").was_paid_on(local_day),
        payment("local").was_recorded_by(maya, at=instant("2026-12-13 20:00Z")),
        group.everyone_is_settled(),
    )
