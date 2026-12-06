from scenarios.casebook import (
    Scenario,
    circle,
    dollars,
    expect,
    group,
    member,
    named_split,
    payment,
    transfer,
)

lin, ari, pat = member("Lin", id=1), member("Ari", id=2), member("Pat", id=3)
club = circle("Club", members=(lin, ari, pat))
tickets = named_split("tickets")
first_payment = payment("ticket-first-payment")
second_payment = payment("ticket-second-payment")

case_third_member_records_payment = Scenario(
    id="payments.third_member_records_transfer",
    title="Pat records the payments on an $18 ticket, including the return of a $2 credit",
    start=club,
    steps=(
        tickets.definition("lin-only")
        .starts_on("2026-05-01", shares={lin: 1})
        .recorded_by(lin, at="2026-05-01T12:00:00Z"),
        ari.covers_bill("ticket", dollars(18), on="2026-05-01", split=tickets).recorded_by(
            ari, at="2026-05-01T13:00:00Z"
        ),
        expect(lin).owes(dollars(18)),
        lin.pays(ari, dollars(10), on="2026-05-01", id=first_payment.id).recorded_by(
            pat, at="2026-05-01T14:00:00Z"
        ),
        expect(first_payment).was_recorded_by(pat, at="2026-05-01T14:00:00Z"),
        expect(group).has_balances({lin: -dollars(8), ari: dollars(8), pat: 0}),
        expect(group).suggests(transfer(lin, ari, dollars(8))),
        lin.pays(ari, dollars(10), on="2026-05-02", id=second_payment.id).recorded_by(
            pat, at="2026-05-02T14:00:00Z"
        ),
        expect(second_payment).was_recorded_by(pat, at="2026-05-02T14:00:00Z"),
        expect(group).has_balances({lin: dollars(2), ari: -dollars(2), pat: 0}),
        expect(group).suggests(transfer(ari, lin, dollars(2))),
        ari.pays(lin, dollars(2), on="2026-05-02", id="return-credit").recorded_by(
            pat, at="2026-05-02T15:00:00Z"
        ),
        expect(payment("return-credit")).was_recorded_by(pat),
        expect(group).has_balances({lin: 0, ari: 0, pat: 0}),
        expect(group).suggests(),
    ),
)
