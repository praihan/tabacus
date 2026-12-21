"""A rent correction changes only the bills that use the corrected agreement.

A renewal can repeat the previous shares and still determine which bills
change when a housemate corrects the earlier agreement.

Related design

- [Effective dates](../../design/splits.md#dates)
- [Correcting a definition](../../design/splits.md#changes)
- [Reopening settled balances](../../design/balances.md#corrections)
"""

from casebook import (
    CalendarDate,
    DatedDefinition,
    Fixture,
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    named_split,
    payment,
    scenario,
    transfer,
)
from scenarios.fixtures.maya_and_jo import jo, maya

rent = named_split("rent")


@scenario(id="splits.correct_middle_month", start=circle("Home", members=(maya, jo)))
def case_correct_middle_month() -> Steps:
    """Correcting October leaves Jo owing $100. September and November keep their shares.

    Maya paid $1,000 each month. Jo sent $1,500 to cover her shares
    of $750 for September, $500 for October and $250 for November.
    Only October was wrong. Jo's share that month was $600.
    """
    sep_terms = rent.definition("sep")
    oct_terms = rent.definition("oct")
    nov_terms = rent.definition("nov")
    sep_bill, oct_bill, nov_bill = expense("sep-rent"), expense("oct-rent"), expense("nov-rent")

    yield sep_terms.starts_on(day("2026-09-01"), weights={maya: 1, jo: 3}).recorded_by(
        maya, at=instant("2026-09-01 09:00Z")
    )
    yield maya.pays_for(sep_bill.id, dollars(1_000), on=day("2026-09-01"), split=rent).recorded_by(
        maya, at=instant("2026-09-01 10:00Z")
    )
    yield oct_terms.starts_on(day("2026-10-01"), weights={maya: 1, jo: 1}).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield maya.pays_for(oct_bill.id, dollars(1_000), on=day("2026-10-01"), split=rent).recorded_by(
        maya, at=instant("2026-10-01 10:00Z")
    )
    yield nov_terms.starts_on(day("2026-11-01"), weights={maya: 3, jo: 1}).recorded_by(
        maya, at=instant("2026-11-01 09:00Z")
    )
    yield maya.pays_for(nov_bill.id, dollars(1_000), on=day("2026-11-01"), split=rent).recorded_by(
        maya, at=instant("2026-11-01 10:00Z")
    )
    yield jo.pays(maya, dollars(1_500), on=day("2026-11-01"), id="in-full").recorded_by(
        jo, at=instant("2026-11-01 14:00Z")
    )
    unchanged = (
        sep_bill.uses_definition(sep_terms),
        sep_bill.has_shares({maya: dollars(250), jo: dollars(750)}),
        oct_bill.uses_definition(oct_terms),
        nov_bill.uses_definition(nov_terms),
        nov_bill.has_shares({maya: dollars(750), jo: dollars(250)}),
        payment("in-full").has_amount(dollars(1_500)),
    )
    yield expect(
        *unchanged,
        oct_bill.has_shares({maya: dollars(500), jo: dollars(500)}),
        group.everyone_is_settled(),
        group.suggests(),
    )

    yield (
        oct_terms.correct_to(weights={maya: 2, jo: 3})
        .recorded_by(jo, at=instant("2026-11-02 07:00Z"))
        .focus_on(jo)
    )
    yield expect(
        *unchanged,
        oct_bill.has_shares({maya: dollars(400), jo: dollars(600)}),
        maya.can_collect(dollars(100)),
        jo.owes(dollars(100)),
        group.suggests(transfer(jo, maya, dollars(100))),
    )

    # November's terms do not free up October 1 for a second definition.
    yield (
        rent.definition("another-october")
        .starts_on(day("2026-10-01"), weights={maya: 1, jo: 1})
        .recorded_by(maya, at=instant("2026-11-02 08:00Z"))
        .expect_rejection(because="Duplicate split and date in this circle.")
    )
    yield expect(
        group.has_edit_count(8),
        *unchanged,
        oct_bill.has_shares({maya: dollars(400), jo: dollars(600)}),
        jo.owes(dollars(100)),
        group.suggests(transfer(jo, maya, dollars(100))),
    )


original = rent.definition("september")
renewal = rent.definition("october")
november_terms = rent.definition("november")
september, october, november = expense("sep"), expense("oct"), expense("nov")
halves = equal_shares(maya, jo)
half_each = {maya: dollars(500), jo: dollars(500)}
corrected = {maya: dollars(400), jo: dollars(600)}
rent_payment = payment("rent-payment")

paid = Fixture(
    id="rent.paid",
    title="Maya paid three $1,000 bills. Jo sent her $1,400.",
    start=circle("Home", members=(maya, jo)),
    steps=(
        original.starts_on(day("2026-09-01"), weights=halves).recorded_by(
            maya, at=instant("2026-09-01 09:00Z")
        ),
        november_terms.starts_on(day("2026-11-01"), weights={maya: 3, jo: 1}).recorded_by(
            jo, at=instant("2026-11-01 10:00Z")
        ),
        *(
            maya.pays_for(bill.id, dollars(1_000), on=day(date), split=rent).recorded_by(
                maya, at=instant("2026-11-05 10:00Z")
            )
            for bill, date in (
                (september, "2026-09-01"),
                (october, "2026-10-01"),
                (november, "2026-11-01"),
            )
        ),
        jo.pays(maya, dollars(1_400), on=day("2026-11-05"), id=rent_payment.id).recorded_by(
            jo, at=instant("2026-11-05 10:15Z")
        ),
    ),
)

other_terms_and_payment = expect(
    september.uses_definition(original),
    november.uses_definition(november_terms),
    november.has_shares({maya: dollars(750), jo: dollars(250)}),
    rent_payment.has_amount(dollars(1_400)),
    group.has_payment_count(1),
    group.has_payment_total(dollars(1_400), sender=jo, recipient=maya),
)
before_correction = expect(
    september.has_shares(half_each),
    october.has_shares(half_each),
    jo.can_collect(dollars(150)),
    maya.owes(dollars(150)),
    group.suggests(transfer(maya, jo, dollars(150))),
)


def renew_then_correct(start: CalendarDate, october_terms: DatedDefinition) -> Steps:
    """Enter the missing renewal, then correct the original 50/50 entry to 40/60."""
    yield expect(october.uses_definition(original))
    yield before_correction
    yield other_terms_and_payment

    entry = renewal.starts_on(start, weights=halves).recorded_by(
        jo, at=instant("2026-11-05 11:00Z")
    )
    yield entry
    yield expect(october.uses_definition(october_terms), group.has_history(*paid.steps, entry))
    yield before_correction
    yield other_terms_and_payment

    yield (
        original.correct_to(weights={maya: 2, jo: 3})
        .recorded_by(maya, at=instant("2026-11-05 12:00Z"))
        .focus_on(jo)
    )
    yield other_terms_and_payment
    yield expect(september.has_shares(corrected), october.uses_definition(october_terms))


@scenario(id="splits.renew_on_bill_date", start=paid)
def case_renew_on_bill_date() -> Steps:
    """The October 1 renewal keeps October at 50/50. Jo can collect $50."""
    yield from renew_then_correct(day("2026-10-01"), renewal)
    yield expect(
        october.has_shares(half_each),
        jo.can_collect(dollars(50)),
        maya.owes(dollars(50)),
        group.suggests(transfer(maya, jo, dollars(50))),
    )


@scenario(id="splits.renew_day_after", start=paid)
def case_renew_day_after() -> Steps:
    """The October 2 renewal leaves October's bill under September's rule. Jo owes $50."""
    yield from renew_then_correct(day("2026-10-02"), original)
    yield expect(
        october.has_shares(corrected),
        jo.owes(dollars(50)),
        maya.can_collect(dollars(50)),
        group.suggests(transfer(jo, maya, dollars(50))),
    )
