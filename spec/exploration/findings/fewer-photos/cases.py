"""A correction reassigns photos in two pairs without changing either archive bill."""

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

ada, bea, cal, dev = (member(name, id=i) for i, name in enumerate(("Ada", "Bea", "Cal", "Dev"), 1))
archive = named_split("archive")
counts = archive.definition("family")
storage, backup = expense("storage"), expense("backup")
saturday = day("2026-12-12")

settled = Fixture(
    id="archive.repaid",
    title="Dev pays both fees on the same 10,000 photos. Each relative reimburses his or her share.",
    start=circle("Family", members=(ada, bea, cal, dev)),
    steps=(
        counts.starts_on(saturday, weights={ada: 500, bea: 4500, cal: 1500, dev: 3500}).recorded_by(
            ada, at=instant("2026-12-12 09:00Z")
        ),
        dev.pays_for(storage.id, cents(1749), on=saturday, split=archive).recorded_by(
            dev, at=instant("2026-12-12 10:00Z")
        ),
        dev.pays_for(backup.id, cents(1799), on=saturday, split=archive).recorded_by(
            dev, at=instant("2026-12-12 10:05Z")
        ),
        *(
            who.pays(dev, cents(amount), on=saturday, id=who.name).recorded_by(
                who, at=instant("2026-12-12 11:00Z")
            )
            for who, amount in ((ada, 178), (bea, 1596), (cal, 532))
        ),
    ),
)


def recount(photos: int) -> Steps:
    """Give one photo from Bea's count to Ada and the specified number from Dev's to Cal."""
    yield expect(
        storage.has_shares({ada: cents(88), bea: cents(787), cal: cents(262), dev: cents(612)}),
        backup.has_shares({ada: cents(90), bea: cents(809), cal: cents(270), dev: cents(630)}),
        group.everyone_is_settled(),
        group.suggests(),
    )
    revision = counts.correct_to(
        weights={ada: 501, bea: 4499, cal: 1500 + photos, dev: 3500 - photos}
    ).recorded_by(cal, at=instant("2026-12-12 13:00Z"))
    yield revision.focus_on(bea)
    yield expect(
        group.has_history(*settled.steps, revision),
        storage.uses_definition(counts),
        backup.uses_definition(counts),
        storage.has_contributions({dev: cents(1749)}),
        backup.has_contributions({dev: cents(1799)}),
        group.has_payment_count(3),
        group.has_payment_total(cents(178), sender=ada, recipient=dev),
        group.has_payment_total(cents(1596), sender=bea, recipient=dev),
        group.has_payment_total(cents(532), sender=cal, recipient=dev),
    )


@scenario(id="archive.twenty_five", start=settled)
def case_twenty_five() -> Steps:
    """Bea's corrected percentage falls but she now owes Ada one cent."""
    yield from recount(25)
    yield expect(
        storage.has_shares({ada: cents(87), bea: cents(787), cal: cents(267), dev: cents(608)}),
        backup.has_shares({ada: cents(90), bea: cents(810), cal: cents(274), dev: cents(625)}),
        ada.can_collect(cents(1)),
        bea.owes(cents(1)),
        cal.owes(cents(9)),
        dev.can_collect(cents(9)),
        group.suggests(transfer(bea, ada, cents(1)), transfer(cal, dev, cents(9))),
    )


@scenario(id="archive.twenty_six", start=settled)
def case_twenty_six() -> Steps:
    """One more photo for Cal leaves Bea and Ada settled."""
    yield from recount(26)
    yield expect(
        storage.has_shares({ada: cents(88), bea: cents(787), cal: cents(267), dev: cents(607)}),
        backup.has_shares({ada: cents(90), bea: cents(809), cal: cents(275), dev: cents(625)}),
        ada.is_settled(),
        bea.is_settled(),
        cal.owes(cents(10)),
        dev.can_collect(cents(10)),
        group.suggests(transfer(cal, dev, cents(10))),
    )
