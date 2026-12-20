"""Settling after one save can move money that the next parking terms send back."""

from casebook import (
    Fixture,
    Steps,
    cents,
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
parking = named_split("parking")
usual = parking.definition("usual")
away = parking.definition("away")
back = parking.definition("back")
halves = equal_shares(maya, jo)
equal_cost = {maya: dollars(150), jo: dollars(150)}
solo_cost = {maya: dollars(300)}
september, october, november = expense("september"), expense("october"), expense("november")
paid = payment("fall")
saturday = day("2026-11-07")
first_save = instant("2026-11-07 09:00Z")
second_save = instant("2026-11-07 17:00Z")
exception = away.starts_on(day("2026-09-01"), weights={maya: 1})
return_to_normal = back.starts_on(day("2026-10-01"), weights=halves)

fall = Fixture(
    id="parking.fall",
    title="Maya pays $300 per month. Jo sends her half of all three bills.",
    start=circle("Home", members=(maya, jo)),
    steps=(
        usual.starts_on(day("2026-08-01"), weights=halves).recorded_by(
            maya, at=instant("2026-08-01 10:00Z")
        ),
        *(
            maya.pays_for(bill.id, dollars(300), on=day(date), split=parking).recorded_by(
                maya, at=instant(f"{date} 12:00Z")
            )
            for date, bill in (
                ("2026-09-01", september),
                ("2026-10-01", october),
                ("2026-11-01", november),
            )
        ),
        jo.pays(maya, dollars(450), on=day("2026-11-02"), id=paid.id).recorded_by(
            jo, at=instant("2026-11-02 13:00Z")
        ),
    ),
)
settled = expect(group.everyone_is_settled(), group.suggests())
opening = expect(
    september.uses_definition(usual),
    october.uses_definition(usual),
    november.uses_definition(usual),
    september.has_shares(equal_cost),
    october.has_shares(equal_cost),
    november.has_shares(equal_cost),
    group.has_payment_count(1),
    group.has_payment_total(dollars(450), sender=jo, recipient=maya),
)
final_shares = expect(
    september.uses_definition(away),
    october.uses_definition(back),
    november.uses_definition(back),
    september.has_shares(solo_cost),
    october.has_shares(equal_cost),
    november.has_shares(equal_cost),
    paid.has_amount(dollars(450)),
)


def september_first() -> Steps:
    yield opening
    yield settled
    yield exception.recorded_by(jo, at=first_save).focus_on(
        maya, note="Maya agreed to cover September while Jo was away."
    )
    yield expect(
        september.uses_definition(away),
        october.uses_definition(away),
        november.uses_definition(away),
        september.has_shares(solo_cost),
        october.has_shares(solo_cost),
        november.has_shares(solo_cost),
        paid.has_amount(dollars(450)),
        maya.owes(dollars(450)),
        jo.can_collect(dollars(450)),
        group.suggests(transfer(maya, jo, dollars(450))),
    )


def pay_for_september() -> Steps:
    yield final_shares
    yield expect(
        group.has_payment_count(0, after=paid),
        maya.owes(dollars(150)),
        jo.can_collect(dollars(150)),
        group.suggests(transfer(maya, jo, dollars(150))),
    )
    yield maya.pays(jo, dollars(150), on=saturday, id="september-only").recorded_by(
        maya, at=instant("2026-11-07 18:00Z")
    )
    yield settled
    yield expect(
        group.has_payment_count(1, after=paid),
        group.has_payment_total(dollars(150), after=paid),
        group.has_payment_total(dollars(150), sender=maya, recipient=jo),
    )


@scenario(id="parking.start_first", start=fall)
def case_start_first() -> Steps:
    """Maya pays the suggested $450. After the second save Jo must send $300 back."""
    yield from september_first()
    yield maya.pays(jo, dollars(450), on=saturday, id="all-three").recorded_by(
        maya, at=instant("2026-11-07 12:00Z")
    )
    yield settled
    yield return_to_normal.recorded_by(jo, at=second_save)
    yield final_shares
    yield expect(
        group.has_payment_total(dollars(450), sender=maya, recipient=jo),
        jo.owes(dollars(300)),
        maya.can_collect(dollars(300)),
        group.suggests(transfer(jo, maya, dollars(300))),
    )
    yield jo.pays(maya, dollars(300), on=saturday, id="return").recorded_by(
        jo, at=instant("2026-11-07 18:00Z")
    )
    yield settled
    yield expect(
        group.has_payment_count(2, after=paid),
        group.has_payment_total(dollars(750), after=paid),
        group.has_payment_total(dollars(300), sender=jo, recipient=maya, after=paid),
    )


@scenario(id="parking.end_first", start=fall)
def case_end_first() -> Steps:
    """Entering the return to halves first leaves nothing to send until both dates are in."""
    yield opening
    yield settled
    yield return_to_normal.recorded_by(jo, at=first_save).focus_on(
        maya, note="Jo enters the date they went back to sharing parking."
    )
    yield settled
    yield expect(
        september.uses_definition(usual),
        october.uses_definition(back),
        november.uses_definition(back),
        september.has_shares(equal_cost),
        october.has_shares(equal_cost),
        november.has_shares(equal_cost),
    )
    yield exception.recorded_by(jo, at=second_save)
    yield from pay_for_september()


@scenario(id="parking.wait", start=fall)
def case_wait() -> Steps:
    """Entering September first also works if Maya waits for both saves before sending."""
    yield from september_first()
    yield return_to_normal.recorded_by(jo, at=second_save)
    yield from pay_for_september()


lee = member("Lee", id=3)
house = Fixture(
    id="parking.house",
    title="Lee helps the two drivers keep track of their parking expenses.",
    start=circle("Home", members=(maya, jo, lee)),
    steps=fall.steps,
)
jo_month = parking.definition("jo")
maya_month = parking.definition("maya")
both_month = parking.definition("both")
jo_only = jo_month.starts_on(day("2026-09-01"), weights={jo: 1})
maya_only = maya_month.starts_on(day("2026-10-01"), weights={maya: 1})
both_again = both_month.starts_on(day("2026-11-01"), weights=halves)
midday = instant("2026-11-07 13:00Z")
morning_payment = instant("2026-11-07 10:00Z")
afternoon_payment = instant("2026-11-07 14:00Z")
evening_payment = instant("2026-11-07 18:00Z")
jo_alone = {jo: dollars(300)}
agreed_months = expect(
    september.uses_definition(jo_month),
    october.uses_definition(maya_month),
    november.uses_definition(both_month),
    september.has_shares(jo_alone),
    october.has_shares(solo_cost),
    november.has_shares(equal_cost),
    paid.has_amount(dollars(450)),
    lee.is_settled(),
)


def start_with_jo() -> Steps:
    """Lee saves Jo’s month while later months still have no start dates of their own."""
    yield opening
    yield settled
    yield jo_only.recorded_by(lee, at=first_save).focus_on(jo)
    yield expect(
        september.has_shares(jo_alone),
        october.has_shares(jo_alone),
        november.has_shares(jo_alone),
        jo.owes(dollars(450)),
        maya.can_collect(dollars(450)),
        group.suggests(transfer(jo, maya, dollars(450))),
    )


@scenario(id="parking.date_order", start=house)
def case_date_order() -> Steps:
    """Following every suggestion as Lee works forward through the months moves $1,200."""
    yield from start_with_jo()
    yield jo.pays(maya, dollars(450), on=saturday, id="morning").recorded_by(jo, at=morning_payment)
    yield settled
    yield maya_only.recorded_by(lee, at=midday)
    yield expect(
        september.has_shares(jo_alone),
        october.has_shares(solo_cost),
        november.has_shares(solo_cost),
        maya.owes(dollars(600)),
        jo.can_collect(dollars(600)),
        group.suggests(transfer(maya, jo, dollars(600))),
    )
    yield maya.pays(jo, dollars(600), on=saturday, id="afternoon").recorded_by(
        maya, at=afternoon_payment
    )
    yield settled
    yield both_again.recorded_by(lee, at=second_save)
    yield agreed_months
    yield expect(
        jo.owes(dollars(150)),
        maya.can_collect(dollars(150)),
        group.suggests(transfer(jo, maya, dollars(150))),
    )
    yield jo.pays(maya, dollars(150), on=saturday, id="evening").recorded_by(jo, at=evening_payment)
    yield settled
    yield expect(
        group.has_payment_count(3, after=paid),
        group.has_payment_total(dollars(1200), after=paid),
        group.has_payment_total(dollars(600), after=paid, sender=jo, recipient=maya),
        group.has_payment_total(dollars(600), after=paid, sender=maya, recipient=jo),
    )


@scenario(id="parking.all_dates", start=house)
def case_all_dates() -> Steps:
    """Waiting for all three saves leaves both drivers settled without another transfer."""
    yield from start_with_jo()
    yield maya_only.recorded_by(lee, at=midday)
    yield expect(
        september.has_shares(jo_alone),
        october.has_shares(solo_cost),
        november.has_shares(solo_cost),
        maya.owes(dollars(150)),
        jo.can_collect(dollars(150)),
        group.suggests(transfer(maya, jo, dollars(150))),
    )
    yield both_again.recorded_by(lee, at=second_save)
    yield agreed_months
    yield settled
    yield expect(
        group.has_payment_count(0, after=paid), group.has_payment_total(cents(0), after=paid)
    )


@scenario(id="parking.reverse_order", start=house)
def case_reverse_order() -> Steps:
    """Saving the return to halves first still moves $300 when the drivers pay each time."""
    yield opening
    yield settled
    yield both_again.recorded_by(lee, at=first_save)
    yield settled
    yield maya_only.recorded_by(lee, at=midday).focus_on(maya)
    yield expect(
        september.has_shares(equal_cost),
        october.has_shares(solo_cost),
        november.has_shares(equal_cost),
        maya.owes(dollars(150)),
        jo.can_collect(dollars(150)),
        group.suggests(transfer(maya, jo, dollars(150))),
    )
    yield maya.pays(jo, dollars(150), on=saturday, id="afternoon").recorded_by(
        maya, at=afternoon_payment
    )
    yield settled
    yield jo_only.recorded_by(lee, at=second_save)
    yield agreed_months
    yield expect(
        jo.owes(dollars(150)),
        maya.can_collect(dollars(150)),
        group.suggests(transfer(jo, maya, dollars(150))),
    )
    yield jo.pays(maya, dollars(150), on=saturday, id="evening").recorded_by(jo, at=evening_payment)
    yield settled
    yield expect(
        group.has_payment_count(2, after=paid),
        group.has_payment_total(dollars(300), after=paid),
        group.has_payment_total(dollars(150), after=paid, sender=jo, recipient=maya),
        group.has_payment_total(dollars(150), after=paid, sender=maya, recipient=jo),
    )


# The actual price for Jo's one day out of ten is $30. Only the opening
# reimbursement varies between paying for that day and paying half.
drivers = circle("Parking", members=(maya, jo, lee))
one_day = parking.definition("one-day")
tenth = one_day.starts_on(day("2026-10-01"), weights={maya: 9, jo: 1})
agreed_costs = {maya: dollars(270), jo: dollars(30)}


def two_months(sent: int) -> Steps:
    yield usual.starts_on(day("2026-08-01"), weights=halves).recorded_by(
        maya, at=instant("2026-08-01 10:00Z")
    )
    for ticket, date in ((september, "2026-09-01"), (october, "2026-10-01")):
        yield maya.pays_for(ticket.id, dollars(300), on=day(date), split=parking).recorded_by(
            maya, at=instant(f"{date} 12:00Z")
        )
    yield jo.pays(maya, dollars(sent), on=day("2026-11-02"), id=paid.id).recorded_by(
        jo, at=instant("2026-11-02 13:00Z")
    )
    yield expect(
        september.has_shares(equal_cost),
        october.has_shares(equal_cost),
        group.has_payment_count(1),
        paid.has_amount(dollars(sent)),
    )
    if sent == 30:
        yield expect(jo.owes(dollars(270)), group.suggests(transfer(jo, maya, dollars(270))))
    else:
        yield settled


def october_then_september(sent: int) -> Steps:
    yield from two_months(sent)
    yield tenth.recorded_by(lee, at=first_save).focus_on(jo)
    yield expect(september.has_shares(equal_cost), october.has_shares(agreed_costs))
    if sent == 30:
        yield expect(group.suggests(transfer(jo, maya, dollars(150))))
        yield jo.pays(maya, dollars(150), on=saturday, id="am").recorded_by(jo, at=morning_payment)
    else:
        yield expect(group.suggests(transfer(maya, jo, dollars(120))))
        yield maya.pays(jo, dollars(120), on=saturday, id="am").recorded_by(
            maya, at=morning_payment
        )
    yield settled
    yield exception.recorded_by(lee, at=second_save)
    yield expect(group.suggests(transfer(maya, jo, dollars(150))))
    yield maya.pays(jo, dollars(150), on=saturday, id="pm").recorded_by(maya, at=evening_payment)
    yield from done_parking(sent)


def september_then_october(sent: int) -> Steps:
    yield from two_months(sent)
    yield exception.recorded_by(lee, at=first_save).focus_on(jo)
    yield expect(
        september.has_shares(solo_cost),
        october.has_shares(solo_cost),
        group.suggests(transfer(maya, jo, dollars(sent))),
    )
    yield maya.pays(jo, dollars(sent), on=saturday, id="am").recorded_by(maya, at=morning_payment)
    yield settled
    yield tenth.recorded_by(lee, at=second_save)
    yield expect(group.suggests(transfer(jo, maya, dollars(30))))
    yield jo.pays(maya, dollars(30), on=saturday, id="pm").recorded_by(jo, at=evening_payment)
    yield from done_parking(sent)


def done_parking(sent: int) -> Steps:
    yield settled
    yield expect(
        september.uses_definition(away),
        september.has_shares(solo_cost),
        october.uses_definition(one_day),
        october.has_shares(agreed_costs),
        paid.has_amount(dollars(sent)),
        group.has_payment_count(2, after=paid),
    )


@scenario(id="parking.october_after_thirty", start=drivers)
def case_october_after_thirty() -> Steps:
    """Jo has already paid the correct $30. Saving October first moves $300."""
    yield from october_then_september(30)
    yield expect(group.has_payment_total(dollars(300), after=paid))


@scenario(id="parking.september_after_thirty", start=drivers)
def case_september_after_thirty() -> Steps:
    """After the same $30, saving September first moves only $60."""
    yield from september_then_october(30)
    yield expect(group.has_payment_total(dollars(60), after=paid))


@scenario(id="parking.october_after_half", start=drivers)
def case_october_after_half() -> Steps:
    """Jo paid the $300 on the original list. October first moves $270."""
    yield from october_then_september(300)
    yield expect(group.has_payment_total(dollars(270), after=paid))


@scenario(id="parking.september_after_half", start=drivers)
def case_september_after_half() -> Steps:
    """After $300, September first moves $330."""
    yield from september_then_october(300)
    yield expect(group.has_payment_total(dollars(330), after=paid))


# Three drivers alternate a parking space over two 14-day passes.
early, late = expense("first-pass"), expense("second-pass")
first_period = parking.definition("first")
second_period = parking.definition("second")
first_days = first_period.starts_on(day("2026-10-01"), weights={maya: 2, jo: 4, lee: 8})
last_days = second_period.starts_on(day("2026-10-15"), weights={maya: 1, jo: 4, lee: 9})
reimbursed = payment("lee")
first_shares = {maya: cents(1429), jo: cents(2857), lee: cents(5714)}
last_shares = {maya: cents(536), jo: cents(2143), lee: cents(4821)}
agreed_passes = expect(
    early.uses_definition(first_period),
    early.has_shares(first_shares),
    late.uses_definition(second_period),
    late.has_shares(last_shares),
    reimbursed.has_amount(dollars(75)),
)


def two_passes() -> Steps:
    yield usual.starts_on(day("2026-09-01"), weights={maya: 2, jo: 6, lee: 6}).recorded_by(
        maya, at=instant("2026-09-01 10:00Z")
    )
    for receipt, price, date in ((early, 100, "2026-10-01"), (late, 75, "2026-10-15")):
        yield maya.pays_for(receipt.id, dollars(price), on=day(date), split=parking).recorded_by(
            maya, at=instant(f"{date} 12:00Z")
        )
    yield expect(
        early.has_shares({maya: cents(1428), jo: cents(4286), lee: cents(4286)}),
        late.has_shares({maya: cents(1072), jo: cents(3214), lee: cents(3214)}),
        group.suggests(transfer(jo, maya, dollars(75)), transfer(lee, maya, dollars(75))),
    )
    for driver, ref in ((jo, "jo"), (lee, reimbursed.id)):
        yield driver.pays(maya, dollars(75), on=day("2026-11-02"), id=ref).recorded_by(
            driver, at=instant("2026-11-02 10:00Z")
        )
    yield expect(group.has_payment_count(2), group.has_payment_total(dollars(150)))
    yield settled


@scenario(id="parking.later_pass_first", start=drivers)
def case_later_pass_first() -> Steps:
    """Lee pays three times and Maya sends Jo a penny when the earlier dates go in last."""
    yield from two_passes()
    yield last_days.recorded_by(jo, at=first_save)
    yield expect(
        early.uses_definition(usual),
        late.has_shares(last_shares),
        group.suggests(transfer(lee, maya, cents(536)), transfer(lee, jo, cents(1071))),
    )
    yield lee.pays(maya, cents(536), on=saturday, id="to-maya").recorded_by(lee, at=morning_payment)
    yield lee.pays(jo, cents(1071), on=saturday, id="to-jo").recorded_by(lee, at=morning_payment)
    yield settled
    yield first_days.recorded_by(jo, at=second_save).focus_on(maya)
    yield agreed_passes
    yield expect(
        maya.owes(cents(1)),
        group.suggests(transfer(maya, jo, cents(1)), transfer(lee, jo, cents(1428))),
    )
    yield maya.pays(jo, cents(1), on=saturday, id="penny").recorded_by(maya, at=evening_payment)
    yield lee.pays(jo, cents(1428), on=saturday, id="rest").recorded_by(lee, at=evening_payment)
    yield settled
    yield expect(
        group.has_payment_count(4, after=reimbursed),
        group.has_payment_count(3, sender=lee, after=reimbursed),
        group.has_payment_total(cents(3036), after=reimbursed),
    )


@scenario(id="parking.earlier_pass_first", start=drivers)
def case_earlier_pass_first() -> Steps:
    """Maya’s two rounding changes cancel. Lee settles both passes in two transfers."""
    yield from two_passes()
    yield first_days.recorded_by(jo, at=first_save).focus_on(maya)
    yield expect(
        early.has_shares(first_shares),
        late.uses_definition(first_period),
        late.has_shares({maya: cents(1071), jo: cents(2143), lee: cents(4286)}),
        maya.is_settled(),
        group.suggests(transfer(lee, jo, dollars(25))),
    )
    yield lee.pays(jo, dollars(25), on=saturday, id="to-jo").recorded_by(lee, at=morning_payment)
    yield settled
    yield last_days.recorded_by(jo, at=second_save)
    yield agreed_passes
    yield expect(maya.can_collect(cents(535)), group.suggests(transfer(lee, maya, cents(535))))
    yield lee.pays(maya, cents(535), on=saturday, id="to-maya").recorded_by(lee, at=evening_payment)
    yield settled
    yield expect(
        group.has_payment_count(2, after=reimbursed),
        group.has_payment_count(2, sender=lee, after=reimbursed),
        group.has_payment_total(cents(3035), after=reimbursed),
    )
