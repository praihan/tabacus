"""Observed payments for one electricity invoice spanning a household move."""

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
    step,
    transfer,
)
from casebook.declaration.vocabulary import ExpenseSplit

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Apartment", members=(maya, jo))
power = named_split("electricity")
together, alone = power.definition("both"), power.definition("maya-alone")
bill = expense("november-electricity")
advance = payment("jo-advance")
last_shared = day("2026-11-15")
issued = day("2026-12-01")


def november_agreement() -> Steps:
    yield together.starts_on(day("2026-11-01"), weights=equal_shares(maya, jo)).recorded_by(
        maya, at=instant("2026-11-01 10:00Z")
    )
    yield jo.pays(maya, dollars(70), on=last_shared, id=advance.id).recorded_by(
        jo, at=instant("2026-11-15 16:00Z")
    )
    yield alone.starts_on(day("2026-11-16"), weights={maya: 1}).recorded_by(
        maya, at=instant("2026-11-16 09:00Z")
    )


@step
def november_bill(split: ExpenseSplit) -> Steps:
    yield maya.pays_for(bill.id, dollars(240), on=issued, split=split).recorded_by(
        maya, at=instant("2026-12-01 10:00Z")
    )
    yield expect(
        bill.has_contributions({maya: dollars(240)}),
        advance.has_amount(dollars(70)),
        advance.was_paid_on(last_shared),
    )


@scenario(id="electricity.invoice_date_only", start=home)
def case_named_split_at_issue() -> Steps:
    """The December 1 invoice uses Maya alone and leaves Jo's full $70 to collect."""
    yield from november_agreement()
    yield november_bill(power)
    yield expect(
        bill.uses_definition(alone),
        bill.has_shares({maya: dollars(240)}),
        group.suggests(transfer(maya, jo, dollars(70))),
        jo.can_collect(dollars(70)),
    )


@scenario(id="electricity.count_resident_days", start=home)
def case_days_each_person_lived_there() -> Steps:
    """Using 30 days for Maya and 15 for Jo asks Jo to send another $10."""
    yield from november_agreement()
    yield november_bill({maya: 30, jo: 15}).focus_on(jo)
    yield expect(
        bill.has_shares({maya: dollars(160), jo: dollars(80)}),
        group.suggests(transfer(jo, maya, dollars(10))),
        jo.owes(dollars(10)),
    )
    yield jo.pays(maya, dollars(10), on=issued, id="top-up").recorded_by(
        jo, at=instant("2026-12-01 11:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="electricity.divide_each_day", start=home)
def case_split_the_daily_cost() -> Steps:
    """Maya returns $10 when each shared day costs Jo $4 and each solo day costs Maya $8."""
    # Count half-days of cost. Each gets 15, plus 30 more for Maya's 15 solo days.
    yield from november_agreement()
    yield november_bill({maya: 45, jo: 15}).focus_on(jo)
    yield expect(
        bill.has_shares({maya: dollars(180), jo: dollars(60)}),
        group.suggests(transfer(maya, jo, dollars(10))),
        jo.can_collect(dollars(10)),
    )
    yield maya.pays(jo, dollars(10), on=issued, id="unused-advance").recorded_by(
        maya, at=instant("2026-12-01 11:00Z")
    )
    yield expect(
        advance.has_amount(dollars(70)),
        group.everyone_is_settled(),
    )
