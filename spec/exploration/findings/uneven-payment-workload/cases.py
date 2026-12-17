"""Observed sender workloads on equally short plans for identical lunch orders."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    transfer,
)
from casebook.declaration.vocabulary import RecordedAction, Transfer

ana, bo, cy, dev, eli = (
    member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli"), 1)
)
lunch_club = circle("Friday lunch", members=(ana, bo, cy, dev, eli))
standard = (
    transfer(ana, cy, dollars(10)),
    transfer(ana, dev, dollars(10)),
    transfer(ana, eli, dollars(10)),
    transfer(bo, eli, dollars(30)),
)
friday = "2026-12-11"


def lunch(date: str, dev_paid: int = 10) -> RecordedAction:
    return (
        expense(f"lunch-{date}")
        .charge(
            dollars(60),
            on=day(date),
            paid_by={cy: dollars(10), dev: dollars(dev_paid), eli: dollars(50 - dev_paid)},
            split=equal_shares(ana, bo),
        )
        .recorded_by(cy, at=instant(f"{date} 12:00Z"))
    )


def send(leg: Transfer, date: str, index: int) -> RecordedAction:
    return leg.sender.pays(
        leg.recipient, leg.amount, on=day(date), id=f"{date}-{index}"
    ).recorded_by(leg.sender, at=instant(f"{date} 13:0{index}Z"))


def follow(plan: tuple[Transfer, ...], date: str, *, start: int = 0) -> Steps:
    for index, leg in enumerate(plan[start:], start):
        yield expect(group.suggests(*plan[index:]))
        yield send(leg, date, index)
    yield expect(group.everyone_is_settled())


@scenario(id="lunch.equal_orders_unequal_transfer_counts", start=lunch_club)
def case_four_fridays() -> Steps:
    """Ana makes twelve transfers and Bo four for four identical Friday orders."""
    first_friday = "2026-11-20"
    yield lunch(first_friday)
    yield expect(group.suggests(*standard))
    yield send(standard[0], first_friday, 0).focus_on(ana)
    yield from follow(standard, first_friday, start=1)

    for date in ("2026-11-27", "2026-12-04", "2026-12-11"):
        yield lunch(date)
        yield from follow(standard, date)
    yield expect(
        group.has_payment_count(12, sender=ana),
        group.has_payment_count(4, sender=bo),
        group.has_payment_total(dollars(120), sender=ana),
        group.has_payment_total(dollars(120), sender=bo),
    )


@scenario(id="lunch.two_transfers_each", start=lunch_club)
def case_two_each() -> Steps:
    """Ana pays Eli $20 first and each buyer settles in two transfers."""
    yield lunch(friday)
    yield expect(group.suggests(*standard))
    yield (
        ana.pays(eli, dollars(20), on=day(friday), id="ana-to-eli")
        .recorded_by(ana, at=instant(f"{friday} 12:30Z"))
        .focus_on(ana)
    )
    yield from follow(
        (
            transfer(ana, cy, dollars(10)),
            transfer(bo, dev, dollars(10)),
            transfer(bo, eli, dollars(20)),
        ),
        friday,
    )
    yield expect(
        group.has_payment_count(2, sender=ana),
        group.has_payment_count(2, sender=bo),
        group.has_payment_total(dollars(30), sender=ana),
        group.has_payment_total(dollars(30), sender=bo),
    )


@scenario(id="lunch.one_pickup_matches_an_order", start=lunch_club)
def case_one_pickup_matches() -> Steps:
    """With $10, $20 and $30 pickups, the group settles in three transfers."""
    yield lunch(friday, dev_paid=20)
    yield from follow(
        (
            transfer(ana, cy, dollars(10)),
            transfer(ana, dev, dollars(20)),
            transfer(bo, eli, dollars(30)),
        ),
        friday,
    )
    yield expect(group.has_payment_count(3))
