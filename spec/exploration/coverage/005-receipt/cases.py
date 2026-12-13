"""Observed balances when two housemates enter the same receipt in different ways."""

from collections.abc import Mapping

from casebook import (
    Money,
    Steps,
    cents,
    circle,
    day,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    transfer,
)
from casebook.declaration.vocabulary import Member

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Household shopping", members=(maya, jo))
saturday = day("2026-12-12")
recorded = instant("2026-12-12 18:00Z")


@scenario(id="receipt.combined", start=home)
def case_combined() -> Steps:
    """One $9.98 receipt leaves both housemates settled."""
    receipt = expense("household-supplies")
    yield receipt.charge(
        cents(998),
        on=saturday,
        paid_by={maya: cents(499), jo: cents(499)},
        split=equal_shares(maya, jo),
    ).recorded_by(maya, at=recorded)
    yield expect(receipt).has_shares({maya: cents(499), jo: cents(499)})
    yield expect(group).everyone_is_settled()
    yield expect(group).suggests()


def _enter_items(
    soap_payer: Member, detergent_payer: Member, price: Money, shares: Mapping[Member, Money]
) -> Steps:
    split = equal_shares(soap_payer, detergent_payer)
    for name, payer in (("dish-soap", soap_payer), ("laundry-detergent", detergent_payer)):
        item = expense(name)
        yield payer.pays_for(item.id, price, on=saturday, split=split).recorded_by(
            soap_payer, at=recorded
        )
        yield expect(item).has_shares(shares)


@scenario(id="receipt.itemized", start=home)
def case_itemized() -> Steps:
    """Two $4.99 entries leave Maya owing Jo one cent."""
    yield from _enter_items(maya, jo, cents(499), {maya: cents(250), jo: cents(249)})
    yield expect(group).has_balances({maya: cents(-1), jo: cents(1)})
    yield expect(group).suggests(transfer(maya, jo, cents(1)))


jo_first, maya_second = member("Jo", id=1), member("Maya", id=2)
other_order = circle("Household shopping", members=(maya_second, jo_first))


@scenario(id="receipt.reversed_member_ids", start=other_order)
def case_reversed_ids() -> Steps:
    """When Jo has the lower ID, the itemized receipt leaves Jo owing Maya one cent."""
    yield from _enter_items(
        maya_second, jo_first, cents(499), {maya_second: cents(249), jo_first: cents(250)}
    )
    yield expect(group).has_balances({maya_second: cents(1), jo_first: cents(-1)})
    yield expect(group).suggests(transfer(jo_first, maya_second, cents(1)))


@scenario(id="receipt.even_price", start=home)
def case_even_price() -> Steps:
    """At $5 per item the separate entries leave both housemates settled."""
    yield from _enter_items(maya, jo, cents(500), {maya: cents(250), jo: cents(250)})
    yield expect(group).everyone_is_settled()
    yield expect(group).suggests()
