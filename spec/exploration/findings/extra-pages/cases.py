"""Adding a participant can raise someone else’s share of a flat fee."""

from casebook import (
    Fixture,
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

ada, bea, cal, eli = (member(name, id=i) for i, name in enumerate(("Ada", "Bea", "Cal", "Eli"), 1))
saturday = day("2026-12-12")
copies = expense("printing")
pages = named_split("pages")
counts = pages.definition("december")
original = {ada: 1, bea: 13, cal: 133}
fee = cents(1_999)
paid = Fixture(
    id="copies.settled",
    title="The first 147 pages cost $19.99. The same fee covers up to 150 pages.",
    start=circle("Copy club", members=(ada, bea, cal, eli)),
    steps=(
        counts.starts_on(saturday, weights=original).recorded_by(
            eli, at=instant("2026-12-12 10:00Z")
        ),
        eli.pays_for(copies.id, fee, on=saturday, split=pages).recorded_by(
            eli, at=instant("2026-12-12 11:00Z")
        ),
        *(
            person.pays(eli, cents(amount), on=saturday, id=person.name).recorded_by(
                person, at=instant("2026-12-12 12:00Z")
            )
            for person, amount in ((ada, 13), (bea, 177), (cal, 1_809))
        ),
    ),
)


def include_eli(missing: int) -> Steps:
    """Eli adds his own pages without changing anyone else's count or the fee."""
    yield expect(
        copies.has_shares({ada: cents(13), bea: cents(177), cal: cents(1_809)}),
        group.everyone_is_settled(),
        group.suggests(),
    )
    revision = counts.correct_to(weights={**original, eli: missing}).recorded_by(
        eli, at=instant("2026-12-12 13:00Z")
    )
    yield revision.focus_on(ada)
    yield expect(
        group.has_history(*paid.steps, revision),
        copies.uses_definition(counts),
        copies.has_contributions({eli: fee}),
        group.has_payment_count(3),
        group.has_payment_total(fee, recipient=eli),
        group.has_payment_total(cents(13), sender=ada),
    )


@scenario(id="copies.two_more", start=paid)
def case_two_more() -> Steps:
    """Adding two pages to the split leaves Ada owing Bea one cent."""
    yield from include_eli(2)
    yield expect(
        copies.has_shares({ada: cents(14), bea: cents(174), cal: cents(1_784), eli: cents(27)}),
        ada.owes(cents(1)),
        bea.can_collect(cents(3)),
        cal.can_collect(cents(25)),
        eli.owes(cents(27)),
        group.suggests(
            transfer(ada, bea, cents(1)),
            transfer(eli, bea, cents(2)),
            transfer(eli, cal, cents(25)),
        ),
    )


@scenario(id="copies.three_more", start=paid)
def case_three_more() -> Steps:
    """Adding three pages instead leaves only Eli to send money."""
    yield from include_eli(3)
    yield expect(
        copies.has_shares({ada: cents(13), bea: cents(173), cal: cents(1_773), eli: cents(40)}),
        ada.is_settled(),
        bea.can_collect(cents(4)),
        cal.can_collect(cents(36)),
        eli.owes(cents(40)),
        group.suggests(transfer(eli, bea, cents(4)), transfer(eli, cal, cents(36))),
    )


# Three separate fees for a second print job.
dee = member("Dee", id=5)
sheets, ink, binding = expense("sheets"), expense("ink"), expense("binding")
quantity = {ada: 2, bea: 3, cal: 5, dee: 190}
batch = circle("Print run", members=(ada, bea, cal, dee, eli))
noon = instant("2026-12-12 12:00Z")


def settle_run(shared_binding: bool) -> Steps:
    """All four reimburse Eli before he adds his missing page to the agreement."""
    yield counts.starts_on(saturday, weights=quantity).recorded_by(eli, at=noon)
    yield eli.pays_for(sheets.id, cents(449), on=saturday, split=pages).recorded_by(eli, at=noon)
    yield eli.pays_for(ink.id, cents(465), on=saturday, split=pages).recorded_by(eli, at=noon)
    yield eli.pays_for(
        binding.id, cents(505), on=saturday, split=pages if shared_binding else quantity
    ).recorded_by(eli, at=noon)
    for who, amount in ((ada, 14), (bea, 21), (cal, 35), (dee, 1349)):
        yield who.pays(eli, cents(amount), on=saturday, id=who.name).recorded_by(who, at=noon)
    yield expect(
        sheets.has_shares({ada: cents(4), bea: cents(7), cal: cents(11), dee: cents(427)}),
        ink.has_shares({ada: cents(5), bea: cents(7), cal: cents(11), dee: cents(442)}),
        binding.has_shares({ada: cents(5), bea: cents(7), cal: cents(13), dee: cents(480)}),
        group.everyone_is_settled(),
        group.suggests(),
    )
    yield counts.correct_to(weights={**quantity, eli: 1}).recorded_by(eli, at=noon).focus_on(bea)
    yield expect(
        sheets.has_shares(
            {ada: cents(5), bea: cents(7), cal: cents(11), dee: cents(424), eli: cents(2)}
        ),
        ink.has_shares(
            {ada: cents(5), bea: cents(7), cal: cents(12), dee: cents(439), eli: cents(2)}
        ),
        group.has_payment_count(4),
        group.has_payment_total(cents(1419), recipient=eli),
        ada.owes(cents(1)),
        cal.owes(cents(1)),
    )


@scenario(id="copies.three_fees", start=batch)
def case_three_fees() -> Steps:
    """On three separate fees the added page raises a different person's cost each time."""
    yield from settle_run(True)
    yield expect(
        binding.uses_definition(counts),
        binding.has_shares(
            {ada: cents(5), bea: cents(8), cal: cents(13), dee: cents(477), eli: cents(2)}
        ),
        bea.owes(cents(1)),
        dee.can_collect(cents(9)),
        eli.owes(cents(6)),
        group.suggests(
            transfer(ada, dee, cents(1)),
            transfer(bea, dee, cents(1)),
            transfer(cal, dee, cents(1)),
            transfer(eli, dee, cents(6)),
        ),
    )


@scenario(id="copies.binding_separate", start=batch)
def case_separate_binding() -> Steps:
    """A one-off split for binding keeps Bea settled. Only Ada and Cal owe a penny each."""
    yield from settle_run(False)
    yield expect(
        binding.has_shares({ada: cents(5), bea: cents(7), cal: cents(13), dee: cents(480)}),
        bea.is_settled(),
        dee.can_collect(cents(6)),
        eli.owes(cents(4)),
        group.suggests(
            transfer(ada, dee, cents(1)), transfer(cal, dee, cents(1)), transfer(eli, dee, cents(4))
        ),
    )
