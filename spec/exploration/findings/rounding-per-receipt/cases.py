"""Observed balances when two housemates enter the same receipt in different ways."""

from collections.abc import Mapping

from casebook import (
    ActionStep,
    Member,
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

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Household shopping", members=(maya, jo))
saturday = day("2026-12-12")
recorded = instant("2026-12-12 18:00Z")


@scenario(id="receipt.combined", start=home)
def case_combined() -> Steps:
    """One $9.98 receipt leaves both housemates settled."""
    receipt = expense("household-supplies")
    yield (
        receipt.charge(
            cents(998),
            on=saturday,
            paid_by={maya: cents(499), jo: cents(499)},
            split=equal_shares(maya, jo),
        )
        .recorded_by(maya, at=recorded)
        .focus_on(maya)
    )
    yield expect(
        receipt.has_shares({maya: cents(499), jo: cents(499)}),
        group.everyone_is_settled(),
        group.suggests(),
    )


def enter_item(
    name: str, price: Money, *, payer: Member, recorder: Member, shares: Mapping[Member, Money]
) -> ActionStep:
    item = expense(name)
    action = payer.pays_for(item.id, price, on=saturday, split=equal_shares(*shares)).recorded_by(
        recorder, at=recorded
    )
    return action.expect(item.has_shares(shares))


@scenario(id="receipt.itemized", start=home)
def case_itemized() -> Steps:
    """Two $4.99 entries leave Maya owing Jo one cent."""
    shares = {maya: cents(250), jo: cents(249)}
    yield enter_item("dish-soap", cents(499), payer=maya, recorder=maya, shares=shares)
    yield enter_item(
        "laundry-detergent", cents(499), payer=jo, recorder=maya, shares=shares
    ).focus_on(maya)
    yield expect(
        group.has_balances({maya: cents(-1), jo: cents(1)}),
        group.suggests(transfer(maya, jo, cents(1))),
    )


jo_first, maya_second = member("Jo", id=1), member("Maya", id=2)
other_order = circle("Household shopping", members=(maya_second, jo_first))


@scenario(id="receipt.reversed_member_ids", start=other_order)
def case_reversed_ids() -> Steps:
    """When Jo has the lower ID, the itemized receipt leaves Jo owing Maya one cent."""
    shares = {maya_second: cents(249), jo_first: cents(250)}
    yield enter_item(
        "dish-soap", cents(499), payer=maya_second, recorder=maya_second, shares=shares
    )
    yield enter_item(
        "laundry-detergent", cents(499), payer=jo_first, recorder=maya_second, shares=shares
    )
    yield expect(
        group.has_balances({maya_second: cents(1), jo_first: cents(-1)}),
        group.suggests(transfer(jo_first, maya_second, cents(1))),
    )


@scenario(id="receipt.even_price", start=home)
def case_even_price() -> Steps:
    """At $5 per item the separate entries leave both housemates settled."""
    shares = {maya: cents(250), jo: cents(250)}
    yield enter_item("dish-soap", cents(500), payer=maya, recorder=maya, shares=shares)
    yield enter_item("laundry-detergent", cents(500), payer=jo, recorder=maya, shares=shares)
    yield expect(
        group.everyone_is_settled(),
        group.suggests(),
    )


# One invoice from a school print shop, with a job and service on each slip.
ana, bo, cy = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3)
gus, hal, ivy = member("Gus", id=4), member("Hal", id=5), member("Ivy", id=6)
school = circle("Print shop", members=(ana, bo, cy, gus, hal, ivy))
bundles = {ana: 6, bo: 7, cy: 8}
slips = {bo: cents(800), cy: cents(1600), gus: cents(4803), hal: cents(4804), ivy: cents(4805)}


def printing(
    name: str, charge: int, cards: tuple[Member, ...], shares: tuple[int, int, int]
) -> ActionStep:
    """Check each entry's actual card slips and the three classes' shares in cents."""
    amount = {person: slips[person] for person in cards}
    a, b, c = shares
    bill = expense(name)
    return (
        bill.charge(cents(charge), on=saturday, paid_by=amount, split=bundles)
        .recorded_by(ana, at=recorded)
        .expect(
            bill.has_contributions(amount),
            bill.has_shares({ana: cents(a), bo: cents(b), cy: cents(c)}),
        )
    )


def reimburse(a: Member, b: Member, c: Member) -> Steps:
    """Check each class representative's debt, the volunteers' credits and the exact plan."""
    yield expect(
        group.has_balances(
            {
                ana: cents(-slips[a].cents),
                bo: cents(-slips[b].cents),
                cy: cents(-slips[c].cents),
                gus: slips[gus],
                hal: slips[hal],
                ivy: slips[ivy],
            }
        ),
        group.has_payment_count(0),
        group.suggests(
            transfer(ana, a, slips[a]), transfer(bo, b, slips[b]), transfer(cy, c, slips[c])
        ),
    )


@scenario(id="printing.invoice", start=school)
def case_print_invoice() -> Steps:
    """One $168.12 entry sends Ana to Gus, Bo to Hal and Cy to Ivy."""
    yield printing("invoice", 16812, (bo, cy, gus, hal, ivy), (4803, 5604, 6405)).focus_on(ana)
    yield from reimburse(gus, hal, ivy)


@scenario(id="printing.lines", start=school)
def case_print_lines() -> Steps:
    """All five lines entered separately produce the same three instructions."""
    yield printing("covers-paper", 800, (bo,), (228, 267, 305))
    yield printing("flyers-ink", 1600, (cy,), (457, 533, 610))
    yield printing("covers-ink", 4803, (gus,), (1372, 1601, 1830))
    yield printing("flyers-trimming", 4804, (hal,), (1373, 1601, 1830))
    yield printing("posters-paper", 4805, (ivy,), (1373, 1602, 1830)).focus_on(ana)
    yield from reimburse(gus, hal, ivy)


@scenario(id="printing.jobs", start=school)
def case_print_jobs() -> Steps:
    """Subtotals for each job send Ana to Hal, Bo to Ivy and Cy to Gus."""
    yield printing("posters", 4805, (ivy,), (1373, 1602, 1830))
    yield printing("covers", 5603, (bo, gus), (1601, 1868, 2134))
    yield printing("flyers", 6404, (cy, hal), (1830, 2135, 2439)).focus_on(ana)
    yield from reimburse(hal, ivy, gus)


@scenario(id="printing.services", start=school)
def case_print_services() -> Steps:
    """Subtotals by service send Ana to Ivy, Bo to Gus and Cy to Hal."""
    yield printing("trimming", 4804, (hal,), (1373, 1601, 1830))
    yield printing("paper", 5605, (bo, ivy), (1602, 1868, 2135))
    yield printing("ink", 6403, (cy, gus), (1830, 2134, 2439)).focus_on(ana)
    yield from reimburse(ivy, gus, hal)
