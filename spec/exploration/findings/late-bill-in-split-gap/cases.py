"""Observed effect of a late storage invoice in a gap between two checked receipts."""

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
    named_split,
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Moving out", members=(maya, jo))
storage = named_split("storage")
shared = storage.definition("shared")
solo = storage.definition("shelves-onward")
move = storage.definition("move-out")
rent, shelves, unit = expense("rent"), expense("shelves"), expense("larger-unit")
last_shared, first_solo, end_month = (day(f"2026-11-{d}") for d in (14, 15, 30))
december = day("2026-12-02")


checked_bills = (
    rent.uses_definition(shared),
    rent.has_shares({maya: dollars(60), jo: dollars(60)}),
    payment("last-half").has_amount(dollars(60)),
    payment("last-half").was_paid_on(last_shared),
    shelves.uses_definition(solo),
    shelves.has_shares({jo: dollars(60)}),
)


def reviewed_storage() -> Steps:
    yield shared.starts_on(day("2026-11-01"), weights=equal_shares(maya, jo)).recorded_by(
        maya, at=instant("2026-11-01 09:00Z")
    )
    yield jo.pays_for(rent.id, dollars(120), on=last_shared, split=storage).recorded_by(
        jo, at=instant("2026-11-14 12:00Z")
    )
    yield maya.pays(jo, dollars(60), on=last_shared, id="last-half").recorded_by(
        maya, at=instant("2026-11-14 16:00Z")
    )
    yield expect(group.everyone_is_settled())
    yield solo.starts_on(end_month, weights={jo: 1}).recorded_by(
        jo, at=instant("2026-11-30 10:00Z")
    )
    yield jo.pays_for(shelves.id, dollars(60), on=end_month, split=storage).recorded_by(
        jo, at=instant("2026-11-30 11:00Z")
    )
    yield expect(*checked_bills)
    yield expect(group.everyone_is_settled())


def cover_gap(time: str) -> ActionStep:
    action = move.starts_on(first_solo, weights={jo: 1}).recorded_by(jo, at=instant(time))
    return action.expect(*checked_bills)


def late_invoice(*, before_move: bool = False) -> ActionStep:
    bill_date = last_shared if before_move else first_solo
    action = jo.pays_for(unit.id, dollars(240), on=bill_date, split=storage).recorded_by(
        jo, at=instant("2026-12-02 10:00Z")
    )
    return action.expect(unit.has_contributions({jo: dollars(240)}))


@scenario(id="storage.check_start_before_invoice", start=home)
def case_cover_gap_before_invoice() -> Steps:
    """Filling the gap changes neither checked receipt and keeps Maya settled on December 2."""
    yield from reviewed_storage()
    yield cover_gap("2026-12-02 09:00Z")
    yield expect(group.everyone_is_settled())
    yield late_invoice().focus_on(maya)
    yield expect(
        unit.uses_definition(move),
        unit.has_shares({jo: dollars(240)}),
        group.everyone_is_settled(),
        group.has_payment_count(0, after=payment("last-half")),
    )


@scenario(id="storage.check_start_after_payment", start=home)
def case_maya_pays_before_checking() -> Steps:
    """Maya sends $120 and Jo sends it back when the solo period starts at the shelves."""
    yield from reviewed_storage()
    yield late_invoice()
    yield expect(
        unit.uses_definition(shared),
        unit.has_shares({maya: dollars(120), jo: dollars(120)}),
        group.suggests(transfer(maya, jo, dollars(120))),
    )
    yield maya.pays(jo, dollars(120), on=december, id="unit-half").recorded_by(
        maya, at=instant("2026-12-02 11:00Z")
    )
    yield expect(group.everyone_is_settled())
    yield cover_gap("2026-12-02 12:00Z").focus_on(maya)
    yield expect(
        unit.uses_definition(move),
        unit.has_shares({jo: dollars(240)}),
        payment("unit-half").has_amount(dollars(120)),
        group.suggests(transfer(jo, maya, dollars(120))),
    )
    yield jo.pays(maya, dollars(120), on=december, id="return-half").recorded_by(
        jo, at=instant("2026-12-02 13:00Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2, after=payment("last-half")),
        group.has_payment_total(dollars(240), after=payment("last-half")),
    )


@scenario(id="storage.invoice_on_last_shared_day", start=home)
def case_invoice_one_day_earlier() -> Steps:
    """Maya really does owe $120 if the late receipt is dated November 14."""
    yield from reviewed_storage()
    yield cover_gap("2026-12-02 09:00Z")
    yield expect(group.everyone_is_settled())
    yield late_invoice(before_move=True)
    yield expect(
        unit.uses_definition(shared),
        unit.has_shares({maya: dollars(120), jo: dollars(120)}),
        group.suggests(transfer(maya, jo, dollars(120))),
    )
