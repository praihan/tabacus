"""A bill's date selects its agreement, even if the bill arrives late or is paid in advance.

Related design

- [Effective dates](../../design/splits.md#dates)
- [Changing an agreement](../../design/splits.md#changes)
- [Correcting a charge](../../design/expenses.md#corrections)
- [When saved changes take effect](../../design/ledger.md#edits)
- [Reopening settled balances](../../design/balances.md#corrections)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

halves = equal_weights(maya, jo)
home = circle("Home", members=(maya, jo))
utilities = named_split("utilities")
october, november = utilities.definition("away"), utilities.definition("both")
gas, power = expense("gas"), expense("power")
corrected_gas = expect(
    gas.uses_definition(october),
    gas.has_shares({maya: dollars(60), jo: dollars(20)}),
    maya.owes(dollars(60)),
    jo.can_collect(dollars(60)),
    group.suggests(suggested_payment(maya, jo, dollars(60))),
)
power_arrived = instant("2026-11-02 12:00Z")


def before_power() -> Steps:
    """Jo spent most of October away and agreed to cover a quarter that month."""
    yield october.starts_on(day("2026-10-01"), weights=halves).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield jo.pays_for(gas.id, dollars(80), on=day("2026-10-16"), split=utilities).recorded_by(
        jo, at=instant("2026-10-16 12:00Z")
    )
    yield expect(
        gas.has_shares({maya: dollars(40), jo: dollars(40)}),
        group.suggests(suggested_payment(maya, jo, dollars(40))),
    )
    yield october.correct(weights={maya: 3, jo: 1}).recorded_by(jo, at=instant("2026-10-17 09:00Z"))
    yield corrected_gas
    yield november.starts_on(day("2026-11-01"), weights=halves).recorded_by(
        maya, at=instant("2026-11-01 09:00Z")
    )
    yield corrected_gas


@scenario(id="splits.late_bill_before_new_terms", start=home)
def case_late_bill_before_new_terms() -> Steps:
    """Jo keeps her quarter share of October's power bill when Maya fixes the price in November.

    Maya pays Jo the $10 left after gas and power offset each other.
    Correcting the power bill from $200 to $160 leaves Maya owing Jo another $10.
    """
    yield from before_power()
    yield (
        maya.pays_for(power.id, dollars(200), on=day("2026-10-31"), split=utilities)
        .recorded_by(maya, at=power_arrived)
        .focus_on(jo)
    )
    yield expect(
        gas.has_shares({maya: dollars(60), jo: dollars(20)}),
        power.uses_definition(october),
        power.has_shares({maya: dollars(150), jo: dollars(50)}),
        jo.can_collect(dollars(10)),
        maya.owes(dollars(10)),
        group.suggests(suggested_payment(maya, jo, dollars(10))),
    )

    yield maya.pays(jo, dollars(10), on=day("2026-11-02"), id="balance").recorded_by(
        maya, at=instant("2026-11-02 13:00Z")
    )
    yield expect(group.everyone_is_settled(), group.suggests())

    yield power.correct(dollars(160)).recorded_by(maya, at=instant("2026-11-03 10:00Z"))
    yield expect(
        power.uses_definition(october),
        power.has_contributions({maya: dollars(160)}),
        power.has_shares({maya: dollars(120), jo: dollars(40)}),
        gas.has_shares({maya: dollars(60), jo: dollars(20)}),
        group.has_payment_count(1),
        group.has_payment_total(dollars(10), sender=maya, recipient=jo),
        jo.can_collect(dollars(10)),
        maya.owes(dollars(10)),
        group.suggests(suggested_payment(maya, jo, dollars(10))),
    )


@scenario(id="splits.late_bill_on_new_terms", start=home)
def case_late_bill_on_new_terms() -> Steps:
    """Jo owes Maya $40 when the November 1 bill uses the new equal split."""
    yield from before_power()
    yield (
        maya.pays_for(power.id, dollars(200), on=day("2026-11-01"), split=utilities)
        .recorded_by(maya, at=power_arrived)
        .focus_on(jo)
    )
    yield expect(
        gas.has_shares({maya: dollars(60), jo: dollars(20)}),
        power.uses_definition(november),
        power.has_shares({maya: dollars(100), jo: dollars(100)}),
        jo.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        group.suggests(suggested_payment(jo, maya, dollars(40))),
    )


lee = member("Lee", id=3)
fees = named_split("workshop")
pair, trio = fees.definition("pair"), fees.definition("three")
invoice, reimbursement = expense("prepaid-class"), payment("first-half")
invoice_day = day("2027-01-05")
paid_day = day("2026-12-12")
thirds = equal_weights(maya, jo, lee)
agreed = pair.starts_on(day("2026-12-01"), weights=halves).recorded_by(
    maya, at=instant("2026-12-01 10:00Z")
)
prepaid = maya.pays_for(invoice.id, dollars(900), on=invoice_day, split=fees).recorded_by(
    maya, at=instant("2026-12-12 10:00Z")
)
sent = jo.pays(maya, dollars(450), on=paid_day, id=reimbursement.id).recorded_by(
    jo, at=instant("2026-12-12 10:30Z")
)
settled = expect(
    invoice.uses_definition(pair),
    invoice.has_shares({maya: dollars(450), jo: dollars(450)}),
    group.everyone_is_settled(),
    group.suggests(),
)
receipt = expect(
    invoice.has_contributions({maya: dollars(900)}),
    reimbursement.is_dated(paid_day),
    group.has_payment_count(1),
    group.has_payment_total(dollars(450), sender=jo, recipient=maya),
)
flat = circle("Flat", members=(maya, jo, lee))
terms_recorded = instant("2026-12-15 10:00Z")


def booking() -> Steps:
    """Maya prepays for January's workshop. Jo sends her half in December."""
    yield agreed
    yield prepaid
    yield expect(group.suggests(suggested_payment(jo, maya, dollars(450))))
    yield sent
    yield receipt
    yield settled


@scenario(id="splits.prepaid_bill_on_start_date", start=flat)
def case_prepaid_bill_on_start_date() -> Steps:
    """On December 15 Lee owes each roommate $150 for the January 5 workshop."""
    yield from booking()
    change = trio.starts_on(invoice_day, weights=thirds).recorded_by(lee, at=terms_recorded)
    yield change.focus_on(lee)
    yield expect(
        group.has_history(agreed, prepaid, sent, change),
        invoice.uses_definition(trio),
        invoice.has_shares({maya: dollars(300), jo: dollars(300), lee: dollars(300)}),
        maya.can_collect(dollars(150)),
        jo.can_collect(dollars(150)),
        lee.owes(dollars(300)),
        group.suggests(
            suggested_payment(lee, maya, dollars(150)), suggested_payment(lee, jo, dollars(150))
        ),
    )
    yield receipt


@scenario(id="splits.prepaid_bill_before_start_date", start=flat)
def case_prepaid_bill_before_start_date() -> Steps:
    """Starting the new terms the day after the workshop leaves all three settled."""
    yield from booking()
    change = trio.starts_on(day("2027-01-06"), weights=thirds).recorded_by(lee, at=terms_recorded)
    yield change.focus_on(lee)
    yield expect(group.has_history(agreed, prepaid, sent, change))
    yield settled
    yield receipt
