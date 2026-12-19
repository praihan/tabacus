"""Changing only Leo and Bo's percentages can leave Maya owing Jo money."""

from casebook import (
    Fixture,
    Member,
    Money,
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
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
leo, bo = member("Leo", id=3), member("Bo", id=4)
power = named_split("studio-power")
terms = power.definition("autumn")
october, november = expense("october"), expense("november")
saturday = day("2026-12-12")
original = {maya: 35, jo: 15, leo: 10, bo: 40}
repaid = Fixture(
    id="power.repaid",
    title="Bo paid both power bills and the other three studio members reimbursed him.",
    start=circle("Studio", members=(maya, jo, leo, bo)),
    steps=(
        terms.starts_on(day("2026-10-01"), weights=original).recorded_by(
            maya, at=instant("2026-10-01 08:00Z")
        ),
        bo.pays_for(october.id, cents(4_001), on=day("2026-10-01"), split=power).recorded_by(
            bo, at=instant("2026-12-12 09:00Z")
        ),
        bo.pays_for(november.id, cents(4_003), on=day("2026-11-01"), split=power).recorded_by(
            bo, at=instant("2026-12-12 09:05Z")
        ),
        *(
            person.pays(bo, cents(amount), on=saturday, id=person.name).recorded_by(
                person, at=instant("2026-12-12 12:00Z")
            )
            for person, amount in ((maya, 2_801), (jo, 1_201), (leo, 800))
        ),
    ),
)
settled = expect(
    october.has_shares({maya: cents(1_400), jo: cents(600), leo: cents(400), bo: cents(1_601)}),
    november.has_shares({maya: cents(1_401), jo: cents(601), leo: cents(400), bo: cents(1_601)}),
    group.everyone_is_settled(),
    group.suggests(),
)


def revise(leo_percent: int, bo_percent: int) -> Steps:
    """Change how Leo and Bo divide their half. Preserve the bills and payments."""
    yield settled
    revised = terms.correct_to(weights={maya: 35, jo: 15, leo: leo_percent, bo: bo_percent})
    entry = revised.recorded_by(leo, at=instant("2026-12-12 15:00Z"))
    yield entry.focus_on(maya)
    yield expect(
        group.has_history(*repaid.steps, entry),
        october.has_contributions({bo: cents(4_001)}),
        november.has_contributions({bo: cents(4_003)}),
        group.has_payment_count(3),
        group.has_payment_total(cents(2_801), sender=maya, recipient=bo),
        group.has_payment_total(cents(1_201), sender=jo, recipient=bo),
        group.has_payment_total(cents(800), sender=leo, recipient=bo),
        group.has_payment_total(cents(4_802), recipient=bo),
    )


@scenario(id="power.redivide", start=repaid)
def case_redivide() -> Steps:
    """With Leo at 20% and Bo at 30%, Maya owes Jo one cent."""
    yield from revise(20, 30)
    yield expect(
        october.has_shares({maya: cents(1_401), jo: cents(600), leo: cents(800), bo: cents(1_200)}),
        november.has_shares(
            {maya: cents(1_401), jo: cents(600), leo: cents(801), bo: cents(1_201)}
        ),
        maya.owes(cents(1)),
        jo.can_collect(cents(1)),
        leo.owes(cents(801)),
        bo.can_collect(cents(801)),
        group.suggests(transfer(maya, jo, cents(1)), transfer(leo, bo, cents(801))),
    )


@scenario(id="power.swap", start=repaid)
def case_swap() -> Steps:
    """Swapping Leo and Bo’s percentages leaves Maya and Jo settled."""
    yield from revise(40, 10)
    yield expect(
        october.has_shares({maya: cents(1_400), jo: cents(600), leo: cents(1_601), bo: cents(400)}),
        november.has_shares(
            {maya: cents(1_401), jo: cents(601), leo: cents(1_601), bo: cents(400)}
        ),
        maya.is_settled(),
        jo.is_settled(),
        leo.owes(cents(2_402)),
        bo.can_collect(cents(2_402)),
        group.suggests(transfer(leo, bo, cents(2_402))),
    )


# Six server invoices are split by counts of files from seven projects.
eli, flo, gus = member("Eli", id=5), member("Flo", id=6), member("Gus", id=7)
projects = (jo, leo, bo, maya, eli, flo, gus)
collective = circle("Hosting", members=projects)
hosting = named_split("hosting")
winter = hosting.definition("winter")
counts = dict(zip(projects, (1037, 1647, 1997, 1965, 1621, 951, 782), strict=True))
revised_counts = dict(zip(projects, (1034, 1645, 1996, 1965, 1622, 953, 785), strict=True))
fees = (
    # Invoice in cents, then each project's posted share before and after the correction.
    (622, (65, 102, 124, 122, 101, 59, 49), (64, 103, 124, 122, 101, 59, 49)),
    (513, (53, 85, 102, 101, 83, 49, 40), (53, 84, 103, 101, 83, 49, 40)),
    (639, (66, 105, 128, 125, 104, 61, 50), (66, 105, 127, 126, 104, 61, 50)),
    (1137, (118, 187, 227, 224, 184, 108, 89), (118, 187, 227, 223, 185, 108, 89)),
    (687, (71, 113, 137, 135, 112, 65, 54), (71, 113, 137, 135, 111, 66, 54)),
    (772, (80, 127, 154, 152, 125, 74, 60), (80, 127, 154, 152, 125, 73, 61)),
)


def posted(values: tuple[int, ...]) -> dict[Member, Money]:
    """Amounts in project order, with Maya fourth."""
    return {p: cents(v) for p, v in zip(projects, values, strict=True)}


def files(one_off: bool) -> Steps:
    """Everyone has paid Maya. Correct six file assignments, leaving Maya's own count alone."""
    when = instant("2026-12-12 12:00Z")
    yield winter.starts_on(saturday, weights=counts).recorded_by(jo, at=when)
    for i, (charge, before, _) in enumerate(fees, 1):
        bill = expense(f"fee-{i}")
        split = counts if one_off and i == 4 else hosting
        yield maya.pays_for(bill.id, cents(charge), on=saturday, split=split).recorded_by(
            maya, at=when
        )
        yield expect(bill.has_shares(posted(before)))
    for person, amount in posted((453, 719, 872, 859, 709, 416, 342)).items():
        if person != maya:
            yield person.pays(maya, amount, on=saturday, id=person.name).recorded_by(
                person, at=when
            )
    yield expect(group.everyone_is_settled(), group.suggests())
    yield (
        winter.correct_to(revised_counts)
        .recorded_by(jo, at=instant("2026-12-12 13:00Z"))
        .focus_on(maya)
    )
    for i, (_, before, after) in enumerate(fees, 1):
        amounts = before if one_off and i == 4 else after
        yield expect(expense(f"fee-{i}").has_shares(posted(amounts)))
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(3511), recipient=maya),
        group.has_payment_total(cents(3511)),
    )


@scenario(id="hosting.all", start=collective)
def case_all_fees() -> Steps:
    """Six bills change, but only Gus needs to send Jo a penny."""
    yield from files(one_off=False)
    yield expect(
        *(person.is_settled() for person in (maya, leo, bo, eli, flo)),
        jo.can_collect(cents(1)),
        gus.owes(cents(1)),
        group.suggests(transfer(gus, jo, cents(1))),
    )


@scenario(id="hosting.five", start=collective)
def case_one_off_fee() -> Steps:
    """Keeping the fourth invoice on a one-off split leaves Maya owing Jo a penny."""
    yield from files(one_off=True)
    yield expect(
        maya.owes(cents(1)),
        jo.can_collect(cents(1)),
        eli.can_collect(cents(1)),
        gus.owes(cents(1)),
        group.suggests(transfer(maya, jo, cents(1)), transfer(gus, eli, cents(1))),
    )
