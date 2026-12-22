"""A Circle starts settled. Only its members can add entries to its ledger.

Related design

- [Membership](../../design/groups.md#membership)
- [Ledger entries](../../design/ledger.md#rules-for-ledger-entries)
"""

from casebook import (
    GroupedSteps,
    Steps,
    cents,
    circle,
    day,
    dollars,
    expect,
    group,
    in_group,
    instant,
    member,
    scenario,
)

sol, uma, guest = member("Sol", id=1), member("Uma", id=2), member("Guest", id=99)
garden = circle("Garden", members=(sol, uma))
kitchen = circle("Kitchen", members=(sol, uma))
advance = sol.pays(uma, dollars(4), on=day("2026-05-01"), id="seeds")


@scenario(id="groups.new_circle", start=garden)
def case_new_circle() -> Steps:
    """A new Circle starts with its founding members settled and an empty history"""
    yield expect(
        group.has_balances({sol: cents(0), uma: cents(0)}),
        group.has_empty_history(),
        group.suggests_no_payments(),
    )


@scenario(
    id="groups.payment_stays_in_its_circle",
    start={"garden": garden, "kitchen": kitchen},
)
def case_payment_stays_in_its_circle() -> GroupedSteps:
    """Sol's $4 payment in Garden leaves the same two people settled in Kitchen."""
    garden = in_group("garden")
    kitchen = in_group("kitchen")

    yield garden(
        sol.pays(uma, dollars(4), on=day("2026-05-01"), id="seeds").recorded_by(
            uma, at=instant("2026-05-01 13:00Z")
        )
    )

    yield garden(
        expect(
            sol.can_collect(dollars(4)),
            uma.owes(dollars(4)),
        )
    )
    yield kitchen(
        expect(
            group.everyone_is_settled(),
            group.has_empty_history(),
            group.suggests_no_payments(),
        )
    )
    yield garden(expect(group.suggests(uma.pay(sol, dollars(4)))))


@scenario(id="groups.outsider_cannot_record", start=garden)
def case_outsider_cannot_record() -> Steps:
    """Only a member of Garden can record its payment"""
    yield advance.recorded_by(guest, at=instant("2026-05-01 13:00Z")).expect_rejection(
        because="The editor must belong to the circle."
    )

    yield expect(
        group.has_empty_history(),
        group.everyone_is_settled(),
    )
