"""Test a price-edit workaround. The model has no action for a merchant refund."""

from casebook import (
    Fixture,
    GroupedSteps,
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    scenario,
    transfer,
)

maya, leo = member("Maya", id=1), member("Leo", id=2)
saturday = day("2026-12-12")
bowling = expense("bowling")
cards = {maya: dollars(10), leo: dollars(10)}
original = bowling.charge(
    dollars(20), on=saturday, paid_by=cards, split=equal_shares(maya, leo)
).recorded_by(leo, at=instant("2026-12-12 12:00Z"))
outing = Fixture(
    id="bowling.paid",
    title="Maya and Leo each paid the alley $10.",
    start=circle("Bowling", members=(maya, leo)),
    steps=(original,),
)
before = expect(
    bowling.has_contributions(cards),
    bowling.has_shares(cards),
    group.has_history(original),
    group.everyone_is_settled(),
    group.suggests(),
)
at_counter = instant("2026-12-12 13:00Z")
zero = {maya: cents(0), leo: cents(0)}
price_cut = bowling.correct_charge(cents(0), paid_by=zero).recorded_by(maya, at=at_counter)
zeroed = expect(
    bowling.has_contributions(zero),
    bowling.has_shares(zero),
    group.has_history(original, price_cut),
    group.has_payment_count(0),
    group.everyone_is_settled(),
    group.suggests(),
)
negative = "An expense amount must be a nonnegative number of whole cents."


@scenario(id="bowling.one_recipient", start=outing)
def case_one_recipient() -> Steps:
    """Maya gets all $20. After a zero-price edit, her $10 to Leo looks like an advance.

    The alley's refund is an external fact. Maya sends Leo his $10 as in the written example.
    """
    yield before
    net = {maya: dollars(-10), leo: dollars(10)}
    yield (
        bowling.correct_charge(cents(0), paid_by=net)
        .recorded_by(maya, at=at_counter)
        .expect_rejection(because=negative)
        .with_note("The alley returned the full $20 to Maya. Her net contribution would be −$10.")
    )
    yield before
    yield price_cut.with_note("Setting both contributions to zero loses who received the refund.")
    yield zeroed
    yield (
        maya.pays(leo, dollars(10), on=saturday, id="leos-half")
        .recorded_by(leo, at=instant("2026-12-12 14:00Z"))
        .focus_on(leo)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(10), sender=maya, recipient=leo),
        leo.owes(dollars(10)),
        maya.can_collect(dollars(10)),
        group.suggests(transfer(leo, maya, dollars(10))),
    )


@scenario(id="bowling.two_recipients", start=outing)
def case_two_recipients() -> Steps:
    """When the alley pays each person $10, the same zero-price entry leaves both settled."""
    yield before
    yield price_cut.focus_on(leo, note="Both cards received $10 directly from the alley.")
    yield zeroed
    yield expect(group.has_payment_total(cents(0)))


@scenario(id="bowling.one_cent_over", start=outing)
def case_one_cent_over() -> Steps:
    """A $10 return to Maya fits the payer fields. A $10.01 return no longer fits."""
    yield before
    net = {maya: cents(0), leo: dollars(10)}
    half = bowling.correct_charge(dollars(10), paid_by=net).recorded_by(maya, at=at_counter)
    after_half = expect(
        bowling.has_contributions(net),
        bowling.has_shares({maya: dollars(5), leo: dollars(5)}),
        group.has_history(original, half),
        group.suggests(transfer(maya, leo, dollars(5))),
    )
    yield half
    yield after_half
    yield (
        bowling.correct_charge(cents(999), paid_by={maya: cents(-1), leo: dollars(10)})
        .recorded_by(maya, at=instant("2026-12-12 13:05Z"))
        .expect_rejection(because=negative)
        .focus_on(maya)
    )
    yield after_half


@scenario(id="bowling.after_settlement", start=circle("Bowling", members=(maya, leo)))
def case_after_settlement() -> Steps:
    """After settling, Maya gets $15 back. Even the smallest credit for her points the wrong way."""
    paid = {maya: dollars(5), leo: dollars(15)}
    yield bowling.charge(
        dollars(20), on=saturday, paid_by=paid, split=equal_shares(maya, leo)
    ).recorded_by(leo, at=instant("2026-12-12 12:00Z"))
    yield expect(group.suggests(transfer(maya, leo, dollars(5))))
    yield maya.pays(leo, dollars(5), on=saturday, id="settle").recorded_by(
        maya, at=instant("2026-12-12 14:00Z")
    )
    yield expect(group.everyone_is_settled(), group.suggests())
    evening = instant("2026-12-12 18:00Z")
    yield (
        bowling.correct_charge(dollars(5), paid_by={maya: dollars(-10), leo: dollars(15)})
        .recorded_by(maya, at=evening)
        .expect_rejection(because=negative)
        .with_note("Maya paid $5 to the alley and got $15 back.")
    )
    revised = {maya: cents(0), leo: dollars(5)}
    yield (
        bowling.correct_charge(dollars(5), paid_by=revised)
        .recorded_by(maya, at=evening)
        .focus_on(maya, note="Give Leo credit for all $5 of the remaining cost.")
    )
    yield expect(
        bowling.has_contributions(revised),
        bowling.has_shares({maya: cents(250), leo: cents(250)}),
        group.has_payment_count(1),
        group.has_payment_total(dollars(5), sender=maya, recipient=leo),
        maya.can_collect(cents(250)),
        leo.owes(cents(250)),
        group.suggests(transfer(leo, maya, cents(250))),
    )


room, van = expense("room"), expense("van")
halves = equal_shares(maya, leo)
room_fee = maya.pays_for(room.id, dollars(100), on=saturday, split=halves).recorded_by(
    maya, at=instant("2026-12-12 08:00Z")
)
room_payment = leo.pays(maya, dollars(50), on=saturday, id="room-half").recorded_by(
    leo, at=instant("2026-12-12 09:00Z")
)
van_fee = leo.pays_for(van.id, dollars(100), on=saturday, split=halves).recorded_by(
    leo, at=instant("2026-12-12 10:00Z")
)
van_payment = maya.pays(leo, dollars(50), on=saturday, id="van-half").recorded_by(
    maya, at=instant("2026-12-12 11:00Z")
)
room_edit = room.correct_charge(dollars(40)).recorded_by(maya, at=instant("2026-12-12 12:00Z"))
van_edit = van.correct_charge(dollars(40)).recorded_by(leo, at=instant("2026-12-12 13:00Z"))
twenties = {maya: dollars(20), leo: dollars(20)}
room_facts = expect(
    room.has_contributions({maya: dollars(40)}),
    room.has_shares(twenties),
    group.has_payment_total(dollars(50), sender=leo, recipient=maya),
)
van_facts = expect(
    van.has_contributions({leo: dollars(40)}),
    van.has_shares(twenties),
    group.has_payment_total(dollars(50), sender=maya, recipient=leo),
)
paid_up = expect(group.everyone_is_settled(), group.suggests())
to_leo = expect(
    maya.owes(dollars(30)),
    leo.can_collect(dollars(30)),
    group.suggests(transfer(maya, leo, dollars(30))),
)


@scenario(id="returns.together", start=circle("Club", members=(maya, leo)))
def case_one_circle() -> Steps:
    """Two price edits cancel the errors in the final balances in a shared Circle."""
    yield room_fee
    yield room_payment
    yield van_fee
    yield van_payment
    yield paid_up
    yield room_edit.with_note("The venue hands Leo $60, even though Maya paid.")
    yield to_leo
    yield van_edit.focus_on(maya, note="The rental desk hands Maya $60, even though Leo paid.")
    yield room_facts
    yield van_facts
    yield expect(group.has_payment_count(2), group.has_payment_total(dollars(100)))
    yield paid_up


@scenario(
    id="returns.apart",
    start={
        "space": circle("Studio", members=(maya, leo)),
        "trip": circle("Rides", members=(maya, leo)),
    },
)
def case_separate_circles() -> GroupedSteps:
    """The same price edits in separate Circles show a $30 instruction each way."""
    space, rides = in_group("space"), in_group("trip")
    yield space(room_fee)
    yield space(room_payment)
    yield rides(van_fee)
    yield rides(van_payment)
    yield space(paid_up)
    yield rides(paid_up)
    yield space(room_edit.with_note("Leo gets $60 from the venue."))
    yield rides(van_edit.focus_on(maya, note="Maya gets $60 from the rental desk."))
    yield space(room_facts)
    yield rides(van_facts)
    yield space(expect(group.has_payment_count(1)))
    yield rides(expect(group.has_payment_count(1)))
    yield space(to_leo)
    yield rides(
        expect(
            leo.owes(dollars(30)),
            maya.can_collect(dollars(30)),
            group.suggests(transfer(leo, maya, dollars(30))),
        )
    )
