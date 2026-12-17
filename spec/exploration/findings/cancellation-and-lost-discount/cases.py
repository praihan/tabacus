"""Prepaid museum tickets lose their group rate when one visitor cancels before checkout."""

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
    named_split,
    payment,
    scenario,
    step,
    transfer,
)
from casebook.declaration.vocabulary import Member, RecordedAction

maya, jo, leo, nia = (member(name, id=i) for i, name in enumerate(("Maya", "Jo", "Leo", "Nia"), 1))
museum = circle("Museum visit", members=(maya, jo, leo, nia))
trip_day = day("2026-12-12")
tickets = named_split("museum-tickets")
terms = tickets.definition("party")
bill = expense("museum-booking")


def pay(sender: Member, recipient: Member, amount: int, key: str, h: int) -> RecordedAction:
    return sender.pays(recipient, dollars(amount), on=trip_day, id=key).recorded_by(
        sender, at=instant(f"2026-12-12 {h:02}:00Z")
    )


def prepayments() -> Steps:
    yield terms.starts_on(trip_day, weights=equal_shares(jo, leo, nia)).recorded_by(
        maya, at=instant("2026-12-12 08:00Z")
    )
    yield maya.pays_for(bill.id, dollars(90), on=trip_day, split=tickets).recorded_by(
        maya, at=instant("2026-12-12 09:00Z")
    )
    for hour, (person, key) in enumerate(
        ((jo, "jo-advance"), (leo, "leo-advance"), (nia, "nia-advance")), 10
    ):
        yield pay(person, maya, 30, key, hour)
    yield expect(group.everyone_is_settled())


def update_price(price: int) -> Steps:
    yield from prepayments()
    yield bill.correct_charge(dollars(2 * price)).recorded_by(maya, at=instant("2026-12-12 13:00Z"))


@step
def adjust_shares(price: int, *, protect: bool) -> Steps:
    # The two visitors keep their $30 fares only if Nia takes on their increases.
    shares = {jo: 30, leo: 30, nia: 2 * (price - 30)} if protect else {jo: price, leo: price}
    yield terms.correct_to(weights=shares).recorded_by(maya, at=instant("2026-12-12 14:00Z"))
    yield expect(
        bill.has_contributions({maya: dollars(2 * price)}),
        bill.has_shares({p: dollars(x) for p, x in shares.items()}),
    )
    for ref in ("jo-advance", "leo-advance", "nia-advance"):
        yield expect(payment(ref).has_amount(dollars(30)))


@scenario(id="museum.free_cancellation_direct", start=museum)
def case_free_cancellation() -> Steps:
    """Nia receives $30 from the two visitors. Maya collects the final $10."""
    yield from update_price(50)
    yield adjust_shares(50, protect=False).focus_on(nia)
    yield expect(
        group.suggests(
            transfer(jo, maya, dollars(10)),
            transfer(jo, nia, dollars(10)),
            transfer(leo, nia, dollars(20)),
        ),
        nia.can_collect(dollars(30)),
    )
    yield pay(jo, maya, 10, "jo-maya", 15)
    yield pay(jo, nia, 10, "jo-nia", 16)
    yield pay(leo, nia, 20, "leo-nia", 17)
    yield expect(group.everyone_is_settled())


@scenario(id="museum.free_cancellation_via_organizer", start=museum)
def case_organizer_returns_the_money() -> Steps:
    """Collecting the two increases and returning the original prepayment also settles everyone."""
    yield from update_price(50)
    yield adjust_shares(50, protect=False)
    yield pay(jo, maya, 20, "jo-maya", 15)
    yield pay(leo, maya, 20, "leo-maya", 16)
    yield expect(group.suggests(transfer(maya, nia, dollars(30))))
    yield pay(maya, nia, 30, "maya-nia", 17)
    yield expect(group.everyone_is_settled())


@scenario(id="museum.protected_fares_nia_owes", start=museum)
def case_nia_owes_ten() -> Steps:
    """Regular $50 tickets leave Nia covering $40 despite getting no ticket."""
    yield from update_price(50)
    yield adjust_shares(50, protect=True).focus_on(nia)
    yield expect(group.suggests(transfer(nia, maya, dollars(10))), nia.owes(dollars(10)))
    yield pay(nia, maya, 10, "protected-fares", 15)
    yield expect(group.everyone_is_settled())


@scenario(id="museum.protected_fares_nia_settled", start=museum)
def case_nia_settled() -> Steps:
    """At $45 per remaining visitor the full $30 advance pays the agreed increases."""
    yield from update_price(45)
    yield adjust_shares(45, protect=True)
    yield expect(group.everyone_is_settled())


@scenario(id="museum.protected_fares_nia_collects", start=museum)
def case_nia_collects_ten() -> Steps:
    """At $40 per remaining visitor Nia can collect $10 of her original $30."""
    yield from update_price(40)
    yield adjust_shares(40, protect=True)
    yield expect(group.suggests(transfer(maya, nia, dollars(10))), nia.can_collect(dollars(10)))
    yield pay(maya, nia, 10, "returned-advance", 15)
    yield expect(group.everyone_is_settled())
