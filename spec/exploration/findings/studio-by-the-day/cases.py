"""Account for one $600 invoice in dated parts. The studio charges $60 per day."""

from casebook import (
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
studio = circle("Artists", members=(maya, jo))
booking = named_split("Studio")
solo = booking.definition("maya")
together = booking.definition("both")
missing = booking.definition("jo")
first, second = expense("first"), expense("second")
rate = dollars(60)
half = dollars(30)
block = dollars(300)
shared = {maya: dollars(150), jo: dollars(150)}
joint = equal_shares(maya, jo)
bill_day = day("2026-10-10")
repayment = payment("studio")
maya_pays = transfer(maya, jo, rate)
jo_pays = transfer(jo, maya, rate)


def dates() -> Steps:
    yield solo.starts_on(day("2026-10-01"), weights={maya: 1}).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield together.starts_on(day("2026-10-06"), weights=joint).recorded_by(
        jo, at=instant("2026-10-06 09:00Z")
    )


def blocks(start: int) -> Steps:
    yield from dates()
    for i, row in enumerate((first, second)):
        yield maya.pays_for(
            row.id, block, on=day(f"2026-10-{start + 5 * i:02d}"), split=booking
        ).recorded_by(maya, at=instant(f"2026-10-10 18:0{i}Z"))
    yield expect(
        first.uses_definition(solo),
        first.has_shares({maya: block}),
        second.uses_definition(together),
        second.has_shares(shared),
    )


def late_terms() -> Steps:
    yield expect(group.suggests(transfer(jo, maya, dollars(150))))
    yield jo.pays(maya, dollars(150), on=bill_day, id=repayment.id).recorded_by(
        jo, at=instant("2026-10-10 18:15Z")
    )
    yield expect(group.everyone_is_settled(), group.suggests())
    yield jo.pays_for("lamp", rate, on=bill_day, split={maya: 1}).recorded_by(
        jo, at=instant("2026-10-10 19:00Z")
    )
    yield expect(jo.can_collect(rate), group.suggests(maya_pays))
    yield (
        missing.starts_on(day("2026-10-04"), weights={jo: 1})
        .recorded_by(jo, at=instant("2026-10-11 10:00Z"))
        .focus_on(
            jo,
            note="Jo used the studio alone on October 4 and 5. They still shared from October 6.",
        )
    )
    yield expect(
        repayment.has_amount(dollars(150)),
        group.has_payment_count(1),
        group.has_payment_total(dollars(150), sender=jo, recipient=maya),
    )


@scenario(id="studio.block_start", start=studio)
def case_block_start() -> Steps:
    """Two blocks dated October 1 and 6 leave Jo collecting $60 until they separate her two days."""
    yield from blocks(1)
    yield from late_terms()
    yield expect(
        first.uses_definition(solo),
        first.has_shares({maya: block}),
        second.uses_definition(together),
        second.has_shares(shared),
        jo.can_collect(rate),
        group.suggests(maya_pays),
    )
    yield (
        first.correct_charge(dollars(180))
        .recorded_by(maya, at=instant("2026-10-11 10:10Z"))
        .with_note(
            "Maya leaves the first three days on this entry and enters the next two separately."
        )
    )
    extra = expense("october-4-and-5")
    yield maya.pays_for(extra.id, dollars(120), on=day("2026-10-04"), split=booking).recorded_by(
        maya, at=instant("2026-10-11 10:11Z")
    )
    yield expect(
        first.has_contributions({maya: dollars(180)}),
        first.has_shares({maya: dollars(180)}),
        extra.has_contributions({maya: dollars(120)}),
        extra.uses_definition(missing),
        extra.has_shares({jo: dollars(120)}),
        second.has_contributions({maya: block}),
        second.has_shares(shared),
        group.has_payment_count(1),
        group.has_payment_total(dollars(150), sender=jo, recipient=maya),
        jo.owes(rate),
        group.suggests(jo_pays),
    )


@scenario(id="studio.days", start=studio)
def case_days() -> Steps:
    """Ten daily entries move exactly $120 to Jo when she adds the missing date."""
    yield from dates()
    for i in range(1, 11):
        yield maya.pays_for(
            f"day-{i}", rate, on=day(f"2026-10-{i:02d}"), split=booking
        ).recorded_by(maya, at=instant(f"2026-10-10 18:{i - 1:02d}Z"))
    for i in range(1, 11):
        row = expense(f"day-{i}")
        yield expect(
            row.uses_definition(solo if i <= 5 else together),
            row.has_shares({maya: rate} if i <= 5 else {maya: half, jo: half}),
        )
    yield from late_terms()
    for i in range(1, 11):
        row = expense(f"day-{i}")
        if i <= 3:
            yield expect(row.uses_definition(solo), row.has_shares({maya: rate}))
        elif i <= 5:
            yield expect(row.uses_definition(missing), row.has_shares({jo: rate}))
        else:
            yield expect(row.uses_definition(together), row.has_shares({maya: half, jo: half}))
    yield expect(jo.owes(rate), group.suggests(jo_pays))


@scenario(id="studio.block_end", start=studio)
def case_block_end() -> Steps:
    """Two blocks dated October 5 and 10 give Jo the entire first five days."""
    yield from blocks(5)
    yield from late_terms()
    yield expect(
        first.uses_definition(missing),
        first.has_shares({jo: block}),
        second.uses_definition(together),
        second.has_shares(shared),
        jo.owes(dollars(240)),
        group.suggests(transfer(jo, maya, dollars(240))),
    )
