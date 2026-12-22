"""Member, agreement and payment IDs identify records within one Circle.

Related design

- [Member identity](../../design/groups.md#identity)
- [Group independence](../../design/groups.md#group-independence)
- [Correcting contributions](../../design/expenses.md#corrections)
- [Changing an agreement](../../design/splits.md#changes)
- [Recording a transfer](../../design/payments.md#recording)
- [Payment IDs](../../design/payments.md#duplicates)
"""

from casebook import (
    GroupedSteps,
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

lee = member("Lee", id=1)
alex2, alex3 = member("Alex", id=2), member("Alex", id=3)


@scenario(
    id="groups.same_name_reimbursement",
    start=circle("Theater", members=(lee, alex2, alex3)),
)
def case_same_name_reimbursement() -> Steps:
    """A corrected receipt leaves Alex with ID 3 owing Alex with ID 2 $90.

    Lee buys two tickets and pays for one at the box office.
    Lee reimburses the wrong Alex for the other ticket.
    """
    saturday = day("2026-11-14")
    ticket = dollars(90)
    tickets = expense("tickets")
    cards = {lee: ticket, alex3: ticket}
    booked = tickets.costs(
        dollars(180), on=saturday, contributions=cards, split={lee: 1}
    ).recorded_by(lee, at=instant("2026-11-14 10:00Z"))
    yield booked
    yield expect(
        tickets.has_contributions(cards),
        tickets.has_shares({lee: dollars(180)}),
        alex2.is_settled(),
        group.suggests(suggested_payment(lee, alex3, ticket)),
    )

    sent = lee.pays(alex3, ticket, on=saturday, id="ticket").recorded_by(
        alex3, at=instant("2026-11-14 11:00Z")
    )
    yield sent
    reimbursement = (
        payment("ticket").was_recorded_by(alex3),
        group.has_payment_total(ticket, sender=lee, recipient=alex3),
    )
    yield expect(
        *reimbursement, group.has_payment_count(1), group.everyone_is_settled(), group.suggests()
    )

    actual = {lee: ticket, alex2: ticket}
    correction = tickets.correct(final_cost=dollars(180), contributions=actual).recorded_by(
        alex2, at=instant("2026-11-14 12:00Z")
    )
    yield correction.focus_on(alex2, note="Alex with ID 2 brings the card slip.")
    yield expect(
        *reimbursement,
        group.has_payment_count(1),
        tickets.has_contributions(actual),
        tickets.has_shares({lee: dollars(180)}),
        lee.is_settled(),
        alex3.owes(ticket),
        alex2.can_collect(ticket),
        group.suggests(suggested_payment(alex3, alex2, ticket)),
    )

    repay = alex3.pays(alex2, ticket, on=saturday, id="repay").recorded_by(
        alex2, at=instant("2026-11-14 15:00Z")
    )
    yield repay
    yield expect(
        *reimbursement,
        group.has_history(booked, sent, correction, repay),
        payment("repay").was_recorded_by(alex2),
        group.has_payment_count(2),
        group.has_payment_total(ticket, sender=alex3, recipient=alex2),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="groups.choir_envelope", start=circle("Choir", members=(alex3, alex2, maya)))
def case_choir_envelope() -> Steps:
    """Two singers named Alex each get credit for $60 from one envelope.

    Maya buys a robe for each singer. They bring her $120 together.
    The two entries share a note and a timestamp. Each needs its own
    payment ID even though the senders are different members.
    """
    saturday = day("2026-09-05")
    robes = expense("robes")
    robe = dollars(60)
    order = maya.pays_for(
        robes.id, dollars(120), on=saturday, split=equal_weights(alex3, alex2)
    ).recorded_by(maya, at=instant("2026-09-05 10:00Z"))
    yield order
    yield expect(
        robes.has_shares({alex2: robe, alex3: robe}),
        group.suggests(suggested_payment(alex2, maya, robe), suggested_payment(alex3, maya, robe)),
    )

    noon = instant("2026-09-05 12:00Z")
    note = "Choir envelope"
    first = alex2.pays(maya, robe, on=saturday, id="first", note=note).recorded_by(maya, at=noon)
    yield first
    half_counted = expect(
        group.has_history(order, first),
        payment("first").has_note(note),
        group.has_payment_count(1),
        group.has_payment_count(0, sender=alex3),
        group.has_payment_total(robe, sender=alex2, recipient=maya),
        maya.can_collect(robe),
        alex2.is_settled(),
        alex3.owes(robe),
        group.suggests(suggested_payment(alex3, maya, robe)),
    )
    yield half_counted
    yield (
        alex3.pays(maya, robe, on=saturday, id="first", note=note)
        .recorded_by(maya, at=noon)
        .expect_rejection(because="Duplicate payment ID in this circle.")
    )
    yield half_counted

    second = alex3.pays(maya, robe, on=saturday, id="second", note=note).recorded_by(maya, at=noon)
    yield second.focus_on(alex3)
    yield expect(
        group.has_history(order, first, second),
        payment("first").has_note(note),
        payment("second").has_note(note),
        group.has_payment_count(2),
        group.has_payment_total(dollars(120), recipient=maya),
        group.has_payment_total(robe, sender=alex2, recipient=maya),
        group.has_payment_total(robe, sender=alex3, recipient=maya),
        group.everyone_is_settled(),
        group.suggests(),
    )


sam = member("Sam", id=3)


@scenario(
    id="groups.same_rent_definition_in_two_circles",
    start={
        "home": circle("Home", members=(maya, jo)),
        "studio": circle("Studio", members=(maya, jo, sam)),
    },
)
def case_same_rent_definition_in_two_circles() -> GroupedSteps:
    """Correcting the apartment split leaves Jo and Sam owing $150 each for the studio.

    Maya uses two studio desks and Jo and Sam use one each.
    Sam only belongs to Studio. Home can reuse the same rent and
    definition IDs for its own agreement after rejecting the studio terms.
    """
    home, studio = in_group("home"), in_group("studio")
    rent = named_split("rent")
    terms = rent.definition("oct")
    first = day("2026-10-01")
    desks = terms.starts_on(first, weights={maya: 2, jo: 1, sam: 1}).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield studio(desks)
    yield home(
        desks.expect_rejection(
            because="Every split participant must belong to the circle."
        ).focus_on(jo, note="Sam only belongs to Studio.")
    )
    yield home(expect(group.has_history(), group.everyone_is_settled(), group.suggests()))

    halves = terms.starts_on(first, weights=equal_weights(maya, jo)).recorded_by(
        maya, at=instant("2026-10-01 09:05Z")
    )
    yield home(halves)
    flat, workspace = expense("apartment"), expense("workspace")
    bill = maya.pays_for(flat.id, dollars(900), on=first, split=rent).recorded_by(
        maya, at=instant("2026-10-01 09:10Z")
    )
    yield home(bill)
    yield home(
        expect(
            group.has_history(halves, bill),
            flat.uses_definition(terms),
            flat.has_shares({maya: dollars(450), jo: dollars(450)}),
            jo.owes(dollars(450)),
            group.suggests(suggested_payment(jo, maya, dollars(450))),
        )
    )
    yield studio(
        maya.pays_for(workspace.id, dollars(600), on=first, split=rent).recorded_by(
            maya, at=instant("2026-10-01 09:15Z")
        )
    )
    studio_rent = expect(
        workspace.uses_definition(terms),
        workspace.has_shares({maya: dollars(300), jo: dollars(150), sam: dollars(150)}),
        group.suggests(
            suggested_payment(jo, maya, dollars(150)), suggested_payment(sam, maya, dollars(150))
        ),
    )
    yield studio(studio_rent)

    amended = terms.correct(weights={maya: 2, jo: 1}).recorded_by(
        jo, at=instant("2026-10-01 10:00Z")
    )
    yield home(amended)
    yield home(
        expect(
            group.has_history(halves, bill, amended),
            flat.uses_definition(terms),
            flat.has_shares({maya: dollars(600), jo: dollars(300)}),
            jo.owes(dollars(300)),
            group.suggests(suggested_payment(jo, maya, dollars(300))),
        )
    )
    yield studio(studio_rent)


@scenario(
    id="groups.same_payment_id_in_two_circles",
    start={
        "home": circle("Home", members=(maya, jo)),
        "studio": circle("Studio", members=(maya, jo)),
    },
)
def case_same_payment_id_in_two_circles() -> GroupedSteps:
    """Jo sends $100. Home counts $60, Studio counts $40 and Jo owes $20 in Studio.

    The friends agree how to divide one transfer and use the same
    payment ID in each Circle. Jo records $60 and Maya records $40.
    """
    home, studio = in_group("home"), in_group("studio")
    thursday, friday = day("2026-12-10"), day("2026-12-11")
    lamp = maya.pays_for("lamp", dollars(60), on=thursday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-12-10 09:00Z")
    )
    mic = maya.pays_for("microphone", dollars(60), on=thursday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-12-10 10:00Z")
    )
    yield home(lamp)
    yield studio(mic)
    for select in (home, studio):
        yield select(expect(group.suggests(suggested_payment(jo, maya, dollars(60)))))

    bank = payment("friday")
    noon, later = instant("2026-12-11 12:00Z"), instant("2026-12-11 12:05Z")
    for_lamp = jo.pays(maya, dollars(60), on=friday, id=bank.id).recorded_by(jo, at=noon)
    for_mic = jo.pays(maya, dollars(40), on=friday, id=bank.id).recorded_by(maya, at=later)
    lamp_paid = expect(
        group.has_history(lamp, for_lamp),
        bank.was_recorded_by(jo, at=noon),
        group.has_payment_count(1),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        group.everyone_is_settled(),
        group.suggests(),
    )
    yield home(for_lamp)
    yield home(lamp_paid)
    yield studio(
        expect(group.has_payment_count(0), group.suggests(suggested_payment(jo, maya, dollars(60))))
    )

    yield studio(for_mic.focus_on(jo))
    yield studio(
        expect(
            group.has_history(mic, for_mic),
            bank.was_recorded_by(maya, at=later),
            group.has_payment_count(1),
            group.has_payment_total(dollars(40), sender=jo, recipient=maya),
            jo.owes(dollars(20)),
            maya.can_collect(dollars(20)),
            group.suggests(suggested_payment(jo, maya, dollars(20))),
        )
    )
    yield home(lamp_paid)
