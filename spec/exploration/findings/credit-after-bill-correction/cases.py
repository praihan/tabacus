"""Correcting September electricity after both housemates have reimbursed Maya."""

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

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
home = circle("Home", members=(maya, jo, leo))
electricity = named_split("electricity")
september = electricity.definition("september")
october = electricity.definition("october")
sep_bill = expense("september-electricity")
oct_bill = expense("october-electricity")
jo_paid = payment("jo-september")
leo_paid = payment("leo-september")
all_three = equal_shares(maya, jo, leo)
settlement_day = day("2026-11-03")


def electricity_bills(october_charge: int) -> Steps:
    yield september.starts_on(day("2026-09-01"), weights=all_three).recorded_by(
        maya, at=instant("2026-09-01 09:00Z")
    )
    yield maya.pays_for(
        sep_bill.id, dollars(120), on=day("2026-09-28"), split=electricity
    ).recorded_by(maya, at=instant("2026-09-28 10:00Z"))
    yield jo.pays(maya, dollars(40), on=day("2026-09-29"), id=jo_paid.id).recorded_by(
        jo, at=instant("2026-09-29 10:00Z")
    )
    yield leo.pays(maya, dollars(40), on=day("2026-09-29"), id=leo_paid.id).recorded_by(
        leo, at=instant("2026-09-29 11:00Z")
    )
    yield expect(group.everyone_is_settled())

    yield october.starts_on(day("2026-10-01"), weights=all_three).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield maya.pays_for(
        oct_bill.id, dollars(october_charge), on=day("2026-10-28"), split=electricity
    ).recorded_by(maya, at=instant("2026-10-28 10:00Z"))


def correct_september() -> ActionStep:
    action = september.correct_to(weights=equal_shares(maya, jo)).recorded_by(
        maya, at=instant("2026-11-03 09:00Z")
    )
    return action.expect(
        sep_bill.has_shares({maya: dollars(60), jo: dollars(60)}),
        oct_bill.uses_definition(october),
        jo_paid.has_amount(dollars(40)),
        leo_paid.has_amount(dollars(40)),
    )


@scenario(id="splits.removed_housemate_collects", start=home)
def case_removed_housemate_collects() -> Steps:
    """Jo pays Maya $40 and Leo $10 after the September correction."""
    yield from electricity_bills(october_charge=90)
    yield correct_september().focus_on(leo)
    yield expect(
        oct_bill.has_shares({maya: dollars(30), jo: dollars(30), leo: dollars(30)}),
        group.has_balances({maya: dollars(40), jo: dollars(-50), leo: dollars(10)}),
        group.suggests(transfer(jo, maya, dollars(40)), transfer(jo, leo, dollars(10))),
    )
    yield jo.pays(maya, dollars(40), on=settlement_day, id="jo-to-maya").recorded_by(
        jo, at=instant("2026-11-03 10:00Z")
    )
    yield expect(group.suggests(transfer(jo, leo, dollars(10))))
    yield jo.pays(leo, dollars(10), on=settlement_day, id="jo-to-leo").recorded_by(
        jo, at=instant("2026-11-03 11:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="splits.removed_housemate_repaid_by_original_recipient", start=home)
def case_original_recipient_repays_leo() -> Steps:
    """If Jo sends Maya $50, Maya can return $10 to Leo and settle the house."""
    yield from electricity_bills(october_charge=90)
    yield correct_september()
    yield jo.pays(maya, dollars(50), on=settlement_day, id="jo-to-maya").recorded_by(
        jo, at=instant("2026-11-03 10:00Z")
    )
    yield expect(group.suggests(transfer(maya, leo, dollars(10))))
    yield maya.pays(leo, dollars(10), on=settlement_day, id="maya-to-leo").recorded_by(
        maya, at=instant("2026-11-03 11:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="splits.october_share_absorbs_september_payment", start=home)
def case_october_absorbs_payment() -> Steps:
    """A $120 October bill uses up Leo's $40 credit and Jo pays only Maya."""
    yield from electricity_bills(october_charge=120)
    yield correct_september().focus_on(leo)
    yield expect(
        oct_bill.has_shares({maya: dollars(40), jo: dollars(40), leo: dollars(40)}),
        leo.is_settled(),
        group.suggests(transfer(jo, maya, dollars(60))),
    )
