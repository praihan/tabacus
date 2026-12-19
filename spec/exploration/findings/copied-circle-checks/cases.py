"""A check copied between Circles resolves its member IDs in the selected Circle."""

from casebook import (
    GroupedSteps,
    Member,
    circle,
    day,
    dollars,
    expect,
    group,
    in_group,
    instant,
    member,
    scenario,
    transfer,
)

home_maya, home_jo = member("Maya", id=1), member("Jo", id=2)
studio_maya, studio_jo = member("Maya", id=2), member("Jo", id=1)
accounts = {
    "home": circle("Home", members=(home_maya, home_jo)),
    "studio": circle("Studio", members=(studio_maya, studio_jo)),
}
home, studio = in_group("home"), in_group("studio")
saturday = day("2026-12-12")
price = dollars(40)
home_due = expect(home_maya.owes(price), group.suggests(transfer(home_maya, home_jo, price)))


def purchases(buyer: Member, payer: Member) -> GroupedSteps:
    """Only the references in the two extra Studio checks vary."""
    yield home(
        home_jo.pays_for("lamp", price, on=saturday, split={home_maya: 1}).recorded_by(
            home_jo, at=instant("2026-12-12 10:00Z")
        )
    )
    yield home(home_due)
    yield studio(
        studio_maya.pays_for("paint", price, on=saturday, split={studio_jo: 1}).recorded_by(
            studio_maya, at=instant("2026-12-12 11:00Z")
        )
    )
    yield studio(
        expect(
            buyer.owes(price),
            studio_maya.can_collect(price),
            group.suggests(transfer(studio_jo, studio_maya, price)),
        )
    )
    yield studio(
        studio_jo.pays(studio_maya, price, on=saturday, id="paint-paid")
        .recorded_by(studio_jo, at=instant("2026-12-12 12:00Z"))
        .focus_on(studio_maya)
    )
    yield studio(
        expect(
            group.has_payment_total(price, sender=buyer, recipient=payer),
            group.has_payment_count(1),
            group.has_payment_total(price, sender=studio_jo, recipient=studio_maya),
            group.has_payment_count(0, sender=studio_maya),
            group.everyone_is_settled(),
            group.suggests(),
        )
    )
    yield home(home_due)
    yield home(expect(group.has_payment_count(0)))


@scenario(id="paint.copied", start=accounts)
def case_copied() -> GroupedSteps:
    """A check using Home's Maya reads Studio's Jo because each has ID 1."""
    yield from purchases(home_maya, home_jo)


@scenario(id="paint.local", start=accounts)
def case_local() -> GroupedSteps:
    """With Studio's own references the check labels match the receipt."""
    yield from purchases(studio_jo, studio_maya)
