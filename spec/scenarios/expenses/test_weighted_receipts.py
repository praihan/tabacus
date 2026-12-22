"""Round each expense separately when several orders use the same proportions.

Related design

- [Rounding proportional shares](../../design/splits.md#rounding)
- [Member order](../../design/groups.md#identity)
- [Settlement plans](../../design/settlement.md#plans)
"""

from casebook import (
    ActionStep,
    Member,
    Steps,
    cents,
    circle,
    day,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    scenario,
    suggested_payment,
)

ana, bo, cy = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3)
gus, hal, ivy = member("Gus", id=4), member("Hal", id=5), member("Ivy", id=6)
saturday, recorded = day("2026-12-12"), instant("2026-12-12 18:00Z")

school = circle("Print shop", members=(ana, bo, cy, gus, hal, ivy))
bundles = {ana: 6, bo: 7, cy: 8}
slips = {bo: cents(800), cy: cents(1600), gus: cents(4803), hal: cents(4804), ivy: cents(4805)}


def _print_job(
    name: str, charge: int, cards: tuple[Member, ...], shares: tuple[int, int, int]
) -> ActionStep:
    """Each card covers one job. Check the three classes' shares in cents, in member order."""
    bill = expense(name)
    amounts = {payer: slips[payer] for payer in cards}
    a, b, c = shares
    return (
        bill.charge(cents(charge), on=saturday, contributions=amounts, split=bundles)
        .recorded_by(ana, at=recorded)
        .expect(
            bill.has_contributions(amounts),
            bill.has_shares({ana: cents(a), bo: cents(b), cy: cents(c)}),
        )
    )


@scenario(id="expenses.print_jobs", start=school)
def case_print_jobs() -> Steps:
    """Subtotals for each job send Ana to Hal, Bo to Ivy and Cy to Gus."""
    yield _print_job("posters", 4805, (ivy,), (1373, 1602, 1830))
    yield _print_job("covers", 5603, (bo, gus), (1601, 1868, 2134))
    yield _print_job("flyers", 6404, (cy, hal), (1830, 2135, 2439)).focus_on(ana)

    # Rounding the whole invoice once would send Ana to Gus, Bo to Hal and Cy to Ivy.
    yield expect(
        group.has_balances(
            {
                ana: cents(-4804),
                bo: cents(-4805),
                cy: cents(-4803),
                gus: slips[gus],
                hal: slips[hal],
                ivy: slips[ivy],
            }
        ),
        group.has_payment_count(0),
        group.suggests(
            suggested_payment(ana, hal, slips[hal]),
            suggested_payment(bo, ivy, slips[ivy]),
            suggested_payment(cy, gus, slips[gus]),
        ),
    )


@scenario(
    id="expenses.two_orders_one_split", start=circle("Print shop", members=(ana, bo, cy, gus))
)
def case_two_orders_one_split() -> Steps:
    """Ana owes Cy $10. Bo owes Gus $29.96. Neither needs a second payment.

    The classes split both print orders in the same ratio. Each time,
    Ana and Bo tie at half a cent and Ana has the lower member ID.
    """
    classes = named_split("classes")
    term = classes.definition("winter")
    yield term.starts_on(saturday, weights={bo: 3, ana: 1}).recorded_by(
        cy, at=instant("2026-12-12 09:00Z")
    )
    posters, cards = expense("posters"), expense("cards")
    shares = {ana: cents(500), bo: cents(1498)}
    yield gus.pays_for(posters.id, cents(1998), on=saturday, split=classes).recorded_by(
        gus, at=instant("2026-12-12 10:00Z")
    )
    yield expect(
        posters.uses_definition(term),
        posters.has_shares(shares),
        posters.has_contributions({gus: cents(1998)}),
        group.suggests(
            suggested_payment(ana, gus, cents(500)), suggested_payment(bo, gus, cents(1498))
        ),
    )
    amounts = {cy: cents(1000), gus: cents(998)}
    yield (
        cards.charge(cents(1998), on=saturday, contributions=amounts, split=classes)
        .recorded_by(cy, at=recorded)
        .focus_on(bo)
    )
    yield expect(
        posters.has_shares(shares),
        cards.uses_definition(term),
        cards.has_shares(shares),
        cards.has_contributions(amounts),
        ana.owes(cents(1000)),
        bo.owes(cents(2996)),
        cy.can_collect(cents(1000)),
        gus.can_collect(cents(2996)),
        group.suggests(
            suggested_payment(ana, cy, cents(1000)), suggested_payment(bo, gus, cents(2996))
        ),
    )
