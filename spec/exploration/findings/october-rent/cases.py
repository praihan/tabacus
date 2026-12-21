"""Correcting the middle of three rent agreements leaves both neighbors intact.

Related design

- [Changes to dated agreements](../../../design/splits.md#changes)
- [Reopening balances](../../../design/balances.md#corrections)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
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
rent = named_split("rent")


@scenario(id="splits.correct_middle_month", start=circle("Home", members=(maya, jo)))
def case_correct_middle_month() -> Steps:
    """Correcting October rent leaves Jo owing $100 after settling three months of rent.

    Maya paid $1,000 each month. Jo sent her $750 for September,
    $500 for October and $250 for November in one transfer.
    Only October was wrong. Jo's share that month was $600.
    """
    sep_terms = rent.definition("sep")
    oct_terms = rent.definition("oct")
    nov_terms = rent.definition("nov")
    september, october, november = expense("sep-rent"), expense("oct-rent"), expense("nov-rent")

    yield sep_terms.starts_on(day("2026-09-01"), weights={maya: 1, jo: 3}).recorded_by(
        maya, at=instant("2026-09-01 09:00Z")
    )
    yield maya.pays_for(september.id, dollars(1000), on=day("2026-09-01"), split=rent).recorded_by(
        maya, at=instant("2026-09-01 10:00Z")
    )
    yield oct_terms.starts_on(day("2026-10-01"), weights={maya: 1, jo: 1}).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield maya.pays_for(october.id, dollars(1000), on=day("2026-10-01"), split=rent).recorded_by(
        maya, at=instant("2026-10-01 10:00Z")
    )
    yield nov_terms.starts_on(day("2026-11-01"), weights={maya: 3, jo: 1}).recorded_by(
        maya, at=instant("2026-11-01 09:00Z")
    )
    yield maya.pays_for(november.id, dollars(1000), on=day("2026-11-01"), split=rent).recorded_by(
        maya, at=instant("2026-11-01 10:00Z")
    )
    yield jo.pays(maya, dollars(1500), on=day("2026-11-01"), id="in-full").recorded_by(
        jo, at=instant("2026-11-01 14:00Z")
    )
    unchanged = (
        september.uses_definition(sep_terms),
        september.has_shares({maya: dollars(250), jo: dollars(750)}),
        october.uses_definition(oct_terms),
        november.uses_definition(nov_terms),
        november.has_shares({maya: dollars(750), jo: dollars(250)}),
        payment("in-full").has_amount(dollars(1500)),
    )
    yield expect(
        *unchanged,
        october.has_shares({maya: dollars(500), jo: dollars(500)}),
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
        october.has_shares({maya: dollars(400), jo: dollars(600)}),
        maya.can_collect(dollars(100)),
        jo.owes(dollars(100)),
        group.suggests(transfer(jo, maya, dollars(100))),
    )

    # The old halves are submitted again after the correction.
    yield (
        rent.definition("another-october")
        .starts_on(day("2026-10-01"), weights={maya: 1, jo: 1})
        .recorded_by(maya, at=instant("2026-11-02 08:00Z"))
        .expect_rejection(because="Duplicate split and date in this circle.")
    )
    yield expect(
        group.has_edit_count(8),
        *unchanged,
        october.has_shares({maya: dollars(400), jo: dollars(600)}),
        jo.owes(dollars(100)),
        group.suggests(transfer(jo, maya, dollars(100))),
    )
