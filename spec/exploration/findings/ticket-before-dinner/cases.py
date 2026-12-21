"""A payment can exceed one credit before the sender settles their whole debt."""

from casebook import (
    Instant,
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

jo, maya, leo = member("Jo", id=1), member("Maya", id=2), member("Leo", id=3)
friends = circle("Friends", members=(jo, maya, leo))
thursday = day("2026-10-08")
friday = day("2026-10-09")
saturday = day("2026-10-10")
ticket = payment("ticket")
fare = dollars(100)
meal = dollars(80)
share = dollars(40)
dinner = leo.pays_for("dinner", meal, on=friday, split=equal_shares(jo, maya)).recorded_by(
    leo, at=instant("2026-10-09 19:00Z")
)


def show_ticket() -> Steps:
    yield maya.pays_for("concert", fare, on=thursday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-10-08 12:00Z")
    )
    yield expect(
        jo.owes(fare),
        maya.can_collect(fare),
        leo.is_settled(),
        group.suggests(transfer(jo, maya, fare)),
    )


def both_bills() -> Steps:
    yield from show_ticket()
    yield dinner
    yield expect(
        jo.owes(dollars(140)),
        maya.can_collect(dollars(60)),
        leo.can_collect(meal),
        group.suggests(transfer(jo, maya, dollars(60)), transfer(jo, leo, meal)),
    )


def finish(recorded_at: Instant) -> Steps:
    yield expect(
        jo.owes(share),
        maya.owes(share),
        leo.can_collect(meal),
        group.suggests(transfer(jo, leo, share), transfer(maya, leo, share)),
        ticket.has_amount(fare),
        ticket.was_paid_on(thursday),
        ticket.was_recorded_by(maya, at=recorded_at),
        group.has_payment_count(1),
        group.has_payment_total(fare, sender=jo, recipient=maya),
    )
    yield jo.pays(leo, share, on=saturday, id="jo-dinner").recorded_by(
        jo, at=instant("2026-10-10 10:00Z")
    )
    yield maya.pays(leo, share, on=saturday, id="maya-dinner").recorded_by(
        maya, at=instant("2026-10-10 11:00Z")
    )
    yield expect(
        group.has_payment_count(3),
        group.has_payment_total(dollars(180)),
        group.has_payment_total(dollars(140), sender=jo),
        group.has_payment_total(share, sender=maya),
        group.has_payment_total(meal, recipient=leo),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="concert.after_dinner", start=friends)
def case_after() -> Steps:
    """Recording $100 when Maya can collect only $60 leaves both friends owing Leo $40."""
    yield from both_bills()
    recorded_at = instant("2026-10-10 09:00Z")
    yield (
        jo.pays(maya, fare, on=thursday, id=ticket.id)
        .recorded_by(maya, at=recorded_at)
        .focus_on(maya)
    )
    yield from finish(recorded_at)


@scenario(id="concert.before_dinner", start=friends)
def case_before() -> Steps:
    """Entering the same $100 on Thursday settles the ticket before Leo buys dinner."""
    yield from show_ticket()
    recorded_at = instant("2026-10-08 15:00Z")
    yield (
        jo.pays(maya, fare, on=thursday, id=ticket.id)
        .recorded_by(maya, at=recorded_at)
        .focus_on(maya)
    )
    yield expect(group.everyone_is_settled(), group.suggests())
    yield dinner
    yield from finish(recorded_at)


@scenario(id="concert.one_transfer", start=friends)
def case_one_transfer() -> Steps:
    """Jo sends her entire $140 debt to Maya. Maya now owes Leo $80."""
    yield from both_bills()
    yield (
        jo.pays(maya, dollars(140), on=saturday, id="both")
        .recorded_by(maya, at=instant("2026-10-10 09:00Z"))
        .focus_on(maya)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(140), sender=jo, recipient=maya),
        group.has_payment_count(0, recipient=leo),
        jo.is_settled(),
        maya.owes(meal),
        leo.can_collect(meal),
        group.suggests(transfer(maya, leo, meal)),
    )


@scenario(id="concert.ten_extra", start=friends)
def case_ten_extra() -> Steps:
    """Jo sends Maya $150. Maya owes $10 back to Jo and $80 to Leo."""
    yield from both_bills()
    yield (
        jo.pays(maya, dollars(150), on=saturday, id="both")
        .recorded_by(maya, at=instant("2026-10-10 09:00Z"))
        .focus_on(maya)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(150), sender=jo, recipient=maya),
        group.has_payment_count(0, recipient=leo),
        jo.can_collect(dollars(10)),
        maya.owes(dollars(90)),
        leo.can_collect(meal),
        group.suggests(transfer(maya, jo, dollars(10)), transfer(maya, leo, meal)),
    )
