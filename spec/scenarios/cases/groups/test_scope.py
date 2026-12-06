from scenarios.casebook import Scenario, circle, dollars, expect, group, member

sol, uma, guest = member("Sol", id=1), member("Uma", id=2), member("Guest", id=99)
garden = circle("Garden", members=(sol, uma))
kitchen = circle("Kitchen", members=(sol, uma))
advance = sol.pays(uma, dollars(4), on="2026-05-01", id="seeds")

case_new_circle = Scenario(
    id="groups.new_circle",
    title="A new Circle starts with its founding members settled and an empty history",
    start=garden,
    steps=(
        expect(group).has_balances({sol: 0, uma: 0}),
        expect(group).has_history(),
        expect(group).suggests(),
    ),
)

case_payment_stays_in_its_circle = Scenario(
    id="groups.payment_stays_in_its_circle",
    title="Sol's $4 payment in Garden leaves the same two people settled in Kitchen",
    start=garden,
    steps=(
        advance.recorded_by(uma, at="2026-05-01T13:00:00Z"),
        expect(sol).can_collect(dollars(4)),
        expect(uma).owes(dollars(4)),
        expect(kitchen).has_balances({sol: 0, uma: 0}),
        expect(kitchen).has_history(),
    ),
)

case_outsider_cannot_record = Scenario(
    id="groups.outsider_cannot_record",
    title="Only a member of Garden can record its payment",
    start=garden,
    steps=(
        expect(group).rejects(
            lambda: advance.recorded_by(guest, at="2026-05-01T13:00:00Z"),
            because="The editor must belong to the circle.",
        ),
        expect(group).has_history(),
        expect(group).has_balances({sol: 0, uma: 0}),
    ),
)
