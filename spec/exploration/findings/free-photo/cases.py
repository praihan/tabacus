"""A zero share shifts two cents and changes every suggested recipient."""

from casebook import (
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
noon = instant("2026-12-12 12:00Z")
dee = member("Dee", id=5)
fran, gus = member("Fran", id=6), member("Gus", id=7)
club = circle("Photo club", members=(ada, bea, cal, dee, eli, fran, gus))
archive = expense("archive")
photos = named_split("photos")
season = photos.definition("season")
cards = {eli: cents(4999), fran: cents(5000)}
opening = {ada: cents(187), bea: cents(312), cal: cents(4500), dee: cents(5000)}
first_plan = group.suggests(
    transfer(ada, eli, cents(187)),
    transfer(bea, eli, cents(312)),
    transfer(cal, eli, cents(4500)),
    transfer(dee, fran, cents(5000)),
)


def include_gus(ada_count: int) -> Steps:
    """Gus finds that one of his photos was also in the archive."""
    owners = {ada: ada_count, bea: 1250, cal: 18000, dee: 20000}
    setup = season.starts_on(saturday, weights=owners).recorded_by(eli, at=noon)
    bill = archive.charge(cents(9999), on=saturday, paid_by=cards, split=photos).recorded_by(
        fran, at=noon
    )
    change = season.correct_to({**owners, gus: 1}).recorded_by(gus, at=instant("2026-12-12 12:05Z"))
    yield setup
    yield bill
    yield expect(
        archive.has_shares(opening), archive.has_contributions(cards), first_plan, gus.is_settled()
    )
    yield change.focus_on(ada, note="One photo is added to the agreement. Gus owes nothing.")
    yield expect(
        group.has_history(setup, bill, change),
        archive.uses_definition(season),
        archive.has_contributions(cards),
        eli.can_collect(cents(4999)),
        fran.can_collect(cents(5000)),
        gus.is_settled(),
        group.has_payment_count(0),
    )


@scenario(id="archive.all_switch", start=club)
def case_everyone_switches() -> Steps:
    """Gus owes nothing, but all four original amounts and recipients change."""
    yield from include_gus(750)
    yield expect(
        archive.has_shares(
            {ada: cents(188), bea: cents(313), cal: cents(4499), dee: cents(4999), gus: cents(0)}
        ),
        group.suggests(
            transfer(ada, fran, cents(188)),
            transfer(bea, fran, cents(313)),
            transfer(cal, fran, cents(4499)),
            transfer(dee, eli, cents(4999)),
        ),
    )


@scenario(id="archive.none_switch", start=club)
def case_no_one_switches() -> Steps:
    """One fewer photo for Ada leaves the original payment list intact."""
    yield from include_gus(749)
    yield expect(archive.has_shares({**opening, gus: cents(0)}), first_plan)
