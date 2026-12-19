"""Keep a member's balance, payment and suggestion together across the viewer boundary."""

from casebook import (
    Member,
    Steps,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    scenario,
    transfer,
)

maya = member("Maya", id=1)
ana = member("Ana", id=2**53)
jo_next = member("Jo", id=2**53 + 1)
jo_later = member("Jo", id=2**53 + 2)
saturday = day("2026-12-12")


def groceries(ana: Member, jo: Member) -> Steps:
    """Maya pays for Ana's $40 and Jo's $60 of groceries. Jo reimburses her first."""
    yield (
        maya.pays_for("groceries", dollars(100), on=saturday, split={ana: 2, jo: 3})
        .recorded_by(maya, at=instant("2026-12-12 12:00Z"))
        .focus_on(jo)
    )
    yield expect(
        ana.owes(dollars(40)),
        jo.owes(dollars(60)),
        maya.can_collect(dollars(100)),
        group.suggests(transfer(ana, maya, dollars(40)), transfer(jo, maya, dollars(60))),
    )
    yield jo.pays(maya, dollars(60), on=saturday, id="jo").recorded_by(
        jo, at=instant("2026-12-12 13:00Z")
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        group.has_payment_count(0, sender=ana),
        jo.is_settled(),
        ana.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        group.suggests(transfer(ana, maya, dollars(40))),
    )


@scenario(id="groceries.adjacent", start=circle("Home", members=(maya, ana, jo_next)))
def case_adjacent() -> Steps:
    """Jo's ID is one higher than Ana's. Only Jo has sent money."""
    yield from groceries(ana, jo_next)


@scenario(id="groceries.apart", start=circle("Home", members=(maya, ana, jo_later)))
def case_apart() -> Steps:
    """Jo's ID is two higher than Ana's. The amounts and senders stay the same."""
    yield from groceries(ana, jo_later)


small_ana = member("Ana", id=2)
power_jo = member("Jo", id=2**60)
nearby_jo = member("Jo", id=2**60 + 1024)


@scenario(id="groceries.power", start=circle("Home", members=(maya, small_ana, power_jo)))
def case_power() -> Steps:
    """Jo's ID is an exact power of two. Nobody else has a large ID."""
    yield from groceries(small_ana, power_jo)


@scenario(id="groceries.nearby", start=circle("Home", members=(maya, small_ana, nearby_jo)))
def case_nearby() -> Steps:
    """Another exactly representable ID also keeps its decimal spelling."""
    yield from groceries(small_ana, nearby_jo)
