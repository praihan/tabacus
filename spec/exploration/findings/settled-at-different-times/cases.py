"""Compare the same two ledgers at the instant Jo records a reimbursement at home."""

from casebook import (
    GroupedSteps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
accounts = {
    "home": circle("Home", members=(maya, jo)),
    "studio": circle("Studio", members=(maya, jo)),
}
home, studio = in_group("home"), in_group("studio")
thursday, friday = day("2026-12-10"), day("2026-12-11")
lamp = expense("lamps")
supplies = expense("paints")
when = instant("2026-12-10 18:00Z")
noon = instant("2026-12-11 12:00Z")
bill = maya.pays_for(lamp.id, dollars(60), on=thursday, split={jo: 1}).recorded_by(maya, at=when)
paints = maya.pays_for(supplies.id, dollars(60), on=thursday, split={jo: 1}).recorded_by(
    maya, at=when
)
paint_money = jo.pays(maya, dollars(60), on=friday, id="paint-money").recorded_by(maya, at=noon)
paid = jo.pays(maya, dollars(60), on=friday, id="lamp-money").recorded_by(jo, at=noon)
both = lamp.correct_charge(dollars(120)).recorded_by(maya, at=noon)
due = expect(
    jo.owes(dollars(60)),
    maya.can_collect(dollars(60)),
    group.suggests(transfer(jo, maya, dollars(60))),
)
settled = expect(group.everyone_is_settled(), group.suggests())
once = expect(
    group.has_payment_count(1), group.has_payment_total(dollars(60), sender=jo, recipient=maya)
)
unpaid = expect(group.has_payment_count(0), group.has_payment_total(dollars(0)))


def bills() -> GroupedSteps:
    """Both ledgers show $60 due before either payment is entered."""
    yield home(bill)
    yield studio(paints)
    for select in (home, studio):
        yield select(due)
        yield select(unpaid)


def at_home() -> GroupedSteps:
    """The lamp payment clears the whole Home balance at this moment."""
    yield home(paid.focus_on(jo))
    yield home(settled)
    yield home(once)
    yield home(expect(group.has_history(bill, paid)))


def both_lamps() -> GroupedSteps:
    """Maya entered the price of one lamp and corrects it to the price of both."""
    yield home(both)
    yield home(due)
    yield home(once)
    yield home(
        expect(
            lamp.has_shares({jo: dollars(120)}),
            lamp.has_contributions({maya: dollars(120)}),
            group.has_history(bill, paid, both),
        )
    )


def end() -> GroupedSteps:
    """Both histories and both final plans match across the two stories."""
    yield studio(expect(group.has_history(paints, paint_money)))
    yield studio(settled)
    yield studio(once)
    yield home(due)
    yield home(once)


@scenario(id="lamps.paint_last", start=accounts)
def case_last() -> GroupedSteps:
    """Home reopens before Studio settles. Jo never clears both balances after the purchases."""
    yield from bills()
    yield from at_home()
    yield studio(expect(group.has_history(paints)))
    yield studio(due)
    yield studio(unpaid)
    yield from both_lamps()
    yield studio(due)
    yield studio(paint_money)
    yield from end()


@scenario(id="lamps.paint_first", start=accounts)
def case_first() -> GroupedSteps:
    """Studio settles first. Jo has cleared both balances when Home records her payment."""
    yield from bills()
    yield studio(paint_money)
    yield from at_home()
    yield studio(expect(group.has_history(paints, paint_money)))
    yield studio(settled)
    yield studio(once)
    yield from both_lamps()
    yield from end()
