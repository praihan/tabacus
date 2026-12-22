"""Exact shares must cover the final cost when entering a bill and after a refund.

Related design

- [Exact amounts](../../design/splits.md#exact-amounts)
- [Participants](../../design/splits.md#participants)
- [Recording a refund](../../design/expenses.md#recording-a-refund)
"""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    dollars,
    exact_shares,
    expect,
    expense,
    group,
    instant,
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(id="splits.free_admission", start=circle("Museum", members=(maya, jo)))
def case_free_admission() -> Steps:
    """Both visitors keep their places in the split when admission is free.

    An empty split and two amounts that cancel each other out both total
    zero, but neither records two valid shares.
    """
    entry = expense("admission")
    sunday = day("2026-10-11")
    yield (
        maya.pays_for(entry.id, cents(0), on=sunday, split=exact_shares({}))
        .recorded_by(maya, at=instant("2026-10-11 10:00Z"))
        .expect_rejection(because="A split needs at least one participant.")
    )
    offsetting = exact_shares({maya: cents(1), jo: cents(-1)})
    yield (
        maya.pays_for(entry.id, cents(0), on=sunday, split=offsetting)
        .recorded_by(maya, at=instant("2026-10-11 10:01Z"))
        .expect_rejection(
            because="A final cost or exact share must be a nonnegative number of whole cents."
        )
    )

    free = {maya: cents(0), jo: cents(0)}
    visit = maya.pays_for(entry.id, cents(0), on=sunday, split=exact_shares(free)).recorded_by(
        maya, at=instant("2026-10-11 10:02Z")
    )
    yield visit
    yield expect(group.has_history(visit), entry.has_shares(free), group.everyone_is_settled())


@scenario(id="splits.returned_ticket", start=circle("Cinema", members=(maya, jo)))
def case_returned_ticket() -> Steps:
    """When Maya returns Jo's $12 ticket, she must revise their exact shares.

    Maya keeps her $18 ticket and receives the refund. Jo owes nothing.
    """
    tickets = expense("tickets")
    saturday = day("2026-10-10")
    short = exact_shares({maya: dollars(18), jo: cents(1_199)})
    yield (
        maya.pays_for(tickets.id, dollars(30), on=saturday, split=short)
        .recorded_by(maya, at=instant("2026-10-10 12:00Z"))
        .expect_rejection(because="Exact shares total 2999 cents. The final cost is 3000 cents.")
    )
    shares = {maya: dollars(18), jo: dollars(12)}
    sale = maya.pays_for(
        tickets.id, dollars(30), on=saturday, split=exact_shares(shares)
    ).recorded_by(maya, at=instant("2026-10-10 12:01Z"))
    yield sale
    yield expect(tickets.has_shares(shares), jo.owes(dollars(12)))

    yield (
        tickets.correct(dollars(18))
        .recorded_by(maya, at=instant("2026-10-10 15:00Z"))
        .expect_rejection(because="Exact shares total 3000 cents. The final cost is 1800 cents.")
    )
    yield expect(group.has_history(sale), tickets.has_shares(shares), jo.owes(dollars(12)))

    revised = {maya: dollars(18), jo: cents(0)}
    refund = tickets.correct(final_cost=dollars(18), split=exact_shares(revised)).recorded_by(
        maya, at=instant("2026-10-10 15:01Z")
    )
    yield refund.focus_on(jo)
    yield expect(
        group.has_history(sale, refund),
        tickets.has_contributions({maya: dollars(18)}),
        tickets.has_shares(revised),
        group.everyone_is_settled(),
    )
