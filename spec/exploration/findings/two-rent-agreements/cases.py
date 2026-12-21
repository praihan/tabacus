"""A named split and a payment ID each belong to one Circle.

Related design

- [Independent Circles](../../../design/groups.md#membership)
- [Changing an agreement](../../../design/splits.md#changes)
- [Payment IDs](../../../design/payments.md#duplicates)
"""

from casebook import (
    GroupedSteps,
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
    named_split,
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
rooms = {"home": circle("Home", members=(maya, jo)), "studio": circle("Studio", members=(maya, jo))}


@scenario(id="groups.rent_terms_stay_in_their_circle", start=rooms)
def case_rent_terms_stay_in_their_circle() -> GroupedSteps:
    """Correcting Home's rent leaves Maya's $150 payment enough for Studio.

    Both Circles call their October agreement rent/oct and the
    reimbursement oct-share. Only Home changes to two shares for Maya and one for Jo.
    """
    home, studio = in_group("home"), in_group("studio")
    rent = named_split("rent")
    october = rent.definition("oct")
    first = day("2026-10-01")
    terms = october.starts_on(first, weights=equal_shares(maya, jo))
    morning = instant("2026-10-01 08:00Z")
    yield home(terms.recorded_by(maya, at=morning))
    yield studio(terms.recorded_by(jo, at=morning))

    flat, workspace = expense("apartment"), expense("workspace")
    yield home(
        maya.pays_for(flat.id, dollars(900), on=first, split=rent).recorded_by(
            maya, at=instant("2026-10-01 09:00Z")
        )
    )
    yield studio(
        jo.pays_for(workspace.id, dollars(300), on=first, split=rent).recorded_by(
            jo, at=instant("2026-10-01 10:00Z")
        )
    )
    share = payment("oct-share")
    yield home(
        jo.pays(maya, dollars(450), on=first, id=share.id).recorded_by(
            jo, at=instant("2026-10-01 11:00Z")
        )
    )
    yield home(
        expect(flat.has_shares({maya: dollars(450), jo: dollars(450)}), group.everyone_is_settled())
    )
    studio_shares = workspace.has_shares({maya: dollars(150), jo: dollars(150)})
    yield studio(expect(studio_shares, group.suggests(transfer(maya, jo, dollars(150)))))

    yield home(
        october.correct_to(weights={maya: 2, jo: 1}).recorded_by(
            jo, at=instant("2026-10-01 12:00Z")
        )
    )
    corrected = expect(
        flat.uses_definition(october),
        flat.has_shares({maya: dollars(600), jo: dollars(300)}),
        share.has_amount(dollars(450)),
        jo.can_collect(dollars(150)),
        maya.owes(dollars(150)),
        group.suggests(transfer(maya, jo, dollars(150))),
    )
    yield home(corrected)

    yield studio(
        maya.pays(jo, dollars(150), on=first, id=share.id)
        .recorded_by(maya, at=instant("2026-10-01 13:00Z"))
        .focus_on(maya, note="Maya pays Studio. Home still has its own $150 due.")
    )
    yield studio(
        expect(
            workspace.uses_definition(october),
            studio_shares,
            share.has_amount(dollars(150)),
            group.everyone_is_settled(),
            group.suggests(),
        )
    )
    yield home(corrected)


lee = member("Lee", id=3)


@scenario(
    id="groups.studio_member_only",
    start={
        "home": circle("Home", members=(maya, jo)),
        "studio": circle("Studio", members=(maya, jo, lee)),
    },
)
def case_studio_member_only() -> GroupedSteps:
    """Lee belongs to Studio. Jo’s share of the apartment rent is still $450.

    Maya uses two studio desks and Jo and Lee use one each.
    Trying those terms at Home must fail, even before the first rent bill.
    """
    home, studio = in_group("home"), in_group("studio")
    rent = named_split("rent")
    terms = rent.definition("oct")
    first = day("2026-10-01")
    desks = terms.starts_on(first, weights={maya: 2, jo: 1, lee: 1}).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield studio(desks)
    yield home(
        desks.expect_rejection(
            because="Every split participant must belong to the circle."
        ).focus_on(jo, note="Lee has no membership at Home.")
    )
    yield home(expect(group.has_history(), group.everyone_is_settled(), group.suggests()))

    halves = terms.starts_on(first, weights=equal_shares(maya, jo)).recorded_by(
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
            group.suggests(transfer(jo, maya, dollars(450))),
        )
    )
    yield studio(
        maya.pays_for(workspace.id, dollars(600), on=first, split=rent).recorded_by(
            maya, at=instant("2026-10-01 09:15Z")
        )
    )
    yield studio(
        expect(
            workspace.uses_definition(terms),
            workspace.has_shares({maya: dollars(300), jo: dollars(150), lee: dollars(150)}),
            group.suggests(transfer(jo, maya, dollars(150)), transfer(lee, maya, dollars(150))),
        )
    )
