"""Jo sends Thursday’s $100 before Maya records it. A book can also arrive late."""

from casebook import (
    ActionStep,
    Instant,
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
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Home", members=(maya, jo))
thursday = day("2026-10-01")
groceries = maya.pays_for(
    "groceries", dollars(200), on=thursday, split=equal_shares(maya, jo)
).recorded_by(maya, at=instant("2026-10-01 12:00Z"))
book = jo.pays_for("book", dollars(40), on=day("2026-10-02"), split={maya: 1}).recorded_by(
    jo, at=instant("2026-10-02 13:00Z")
)
rail_pass = maya.pays_for(
    "rail-pass", dollars(80), on=day("2026-10-03"), split={jo: 1}
).recorded_by(maya, at=instant("2026-10-03 13:00Z"))
paid = payment("groceries-money")
sent = jo.pays(maya, dollars(100), on=thursday, id=paid.id)
opening = groceries.expect(
    jo.owes(dollars(100)),
    group.suggests(transfer(jo, maya, dollars(100))),
).with_note("Jo sends Maya the suggested $100 on Thursday afternoon.")
before_friday_entry = book.expect(
    jo.owes(dollars(60)),
    group.suggests(transfer(jo, maya, dollars(60))),
    group.has_payment_count(0),
)
book_credit = expect(
    jo.can_collect(dollars(40)),
    maya.owes(dollars(40)),
    group.suggests(transfer(maya, jo, dollars(40))),
)
saturday_close = expect(
    jo.owes(dollars(40)),
    maya.can_collect(dollars(40)),
    group.suggests(transfer(jo, maya, dollars(40))),
    paid.was_paid_on(thursday),
    group.has_payment_count(1),
    group.has_payment_total(dollars(100), sender=jo, recipient=maya),
)


def enter(at: Instant) -> ActionStep:
    """Maya records the transfer she received on Thursday."""
    return (
        sent.recorded_by(maya, at=at)
        .focus_on(jo)
        .expect(
            paid.was_paid_on(thursday),
            paid.was_recorded_by(maya, at=at),
            paid.has_amount(dollars(100)),
            group.has_payment_count(1),
        )
    )


@scenario(id="groceries.thursday", start=home)
def case_thursday() -> Steps:
    """When recorded on Thursday, Jo's $100 settles both members."""
    yield opening
    yield enter(instant("2026-10-01 15:00Z"))
    yield expect(group.everyone_is_settled(), group.suggests())
    yield book
    yield book_credit
    yield rail_pass
    yield saturday_close


@scenario(id="groceries.friday", start=home)
def case_friday() -> Steps:
    """When recorded on Friday, the same $100 leaves Jo with $40 to collect."""
    yield opening
    yield before_friday_entry
    yield enter(instant("2026-10-02 15:00Z"))
    yield book_credit
    yield rail_pass
    yield saturday_close


@scenario(id="groceries.saturday", start=home)
def case_saturday() -> Steps:
    """When recorded on Saturday, the same $100 leaves Jo owing $40."""
    yield opening
    yield before_friday_entry
    yield rail_pass.expect(
        jo.owes(dollars(140)),
        group.suggests(transfer(jo, maya, dollars(140))),
        group.has_payment_count(0),
    )
    yield enter(instant("2026-10-03 15:00Z"))
    yield saturday_close


old_book = jo.pays_for("book", dollars(40), on=day("2026-09-30"), split={maya: 1}).recorded_by(
    jo, at=instant("2026-10-01 14:00Z")
)


def missed_receipt() -> Steps:
    yield groceries.expect(
        jo.owes(dollars(100)), group.suggests(transfer(jo, maya, dollars(100)))
    ).with_note("Jo follows the $100 suggestion at 13:00 on Thursday.")
    yield old_book.with_note("At 14:00 Jo remembers the book she bought for Maya on Wednesday.")
    yield expect(
        group.has_history(groceries, old_book),
        group.has_payment_count(0),
        jo.owes(dollars(60)),
        group.suggests(transfer(jo, maya, dollars(60))),
    )


@scenario(id="groceries.old_book", start=home)
def case_old_book() -> Steps:
    """Jo owes $100 when she sends, $60 after the book and $140 when Maya records the transfer."""
    yield from missed_receipt()
    yield rail_pass.expect(jo.owes(dollars(140)), group.suggests(transfer(jo, maya, dollars(140))))
    at = instant("2026-10-03 15:00Z")
    yield enter(at)
    yield expect(group.has_history(groceries, old_book, rail_pass, sent.recorded_by(maya, at=at)))
    yield saturday_close


@scenario(id="groceries.before_pass", start=home)
def case_before_pass() -> Steps:
    """Maya records the transfer after the book but before the rail pass. Jo can collect $40."""
    yield from missed_receipt()
    at = instant("2026-10-01 15:00Z")
    yield enter(at)
    yield book_credit
    yield rail_pass
    yield expect(group.has_history(groceries, old_book, sent.recorded_by(maya, at=at), rail_pass))
    yield saturday_close


# Jo follows an entire suggestion. Only the day of her transfer is known.
leo = member("Leo", id=3)
household = circle("Household", members=(maya, jo, leo))
to_maya = transfer(jo, maya, dollars(100))
logged = instant("2026-10-01 16:00Z")


def same_day(card: Member) -> Steps:
    pass_receipt = card.pays_for("rail-pass", dollars(80), on=thursday, split={jo: 1}).recorded_by(
        leo, at=instant("2026-10-01 14:00Z")
    )
    yield groceries
    yield expect(jo.owes(dollars(100)), group.suggests(to_maya))
    yield pass_receipt
    yield expect(jo.owes(dollars(180)), group.has_payment_count(0))
    if card == leo:
        yield expect(group.suggests(to_maya, transfer(jo, leo, dollars(80))))
    else:
        yield expect(group.suggests(transfer(jo, maya, dollars(180))))
    yield enter(logged).with_note(
        "Jo followed one full suggestion when she sent the money. Maya records it at 16:00."
    )
    yield expect(
        group.has_history(groceries, pass_receipt, sent.recorded_by(maya, at=logged)),
        group.has_payment_total(dollars(100), sender=jo, recipient=maya),
        jo.owes(dollars(80)),
        card.can_collect(dollars(80)),
        group.suggests(transfer(jo, card, dollars(80))),
    )


@scenario(id="groceries.leo_card", start=household)
def case_leo_card() -> Steps:
    """Jo’s $100 to Maya matches a whole suggestion before and after Leo enters his receipt."""
    yield from same_day(leo)
    yield expect(maya.is_settled())


@scenario(id="groceries.maya_card", start=household)
def case_maya_card() -> Steps:
    """With the rail pass also on Maya’s card, only the earlier list suggests $100."""
    yield from same_day(maya)
    yield expect(leo.is_settled())
