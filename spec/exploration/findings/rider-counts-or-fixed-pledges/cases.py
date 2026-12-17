"""The same submitted shuttle shares and reimbursements can describe two different agreements."""

from collections.abc import Mapping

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

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
family = circle("Family shuttle", members=(maya, jo, leo))
shuttle = named_split("shuttle")
terms = shuttle.definition("december")
fare = expense("airport-van")
saturday = day("2026-12-12")


def booking() -> Steps:
    yield terms.starts_on(saturday, weights=equal_shares(maya, jo, leo)).recorded_by(
        maya, at=instant("2026-12-12 08:00Z")
    )
    yield maya.pays_for(fare.id, dollars(120), on=saturday, split=shuttle).recorded_by(
        maya, at=instant("2026-12-12 09:00Z")
    )
    yield expect(
        fare.uses_definition(terms),
        fare.has_shares({p: dollars(40) for p in (maya, jo, leo)}),
    )


@step
def submits_own_change(person: Member, h: int) -> Steps:
    weights = {p: (2 if p == person else 1) for p in (maya, jo, leo)}
    yield terms.correct_to(weights=weights).recorded_by(
        person, at=instant(f"2026-12-12 {h:02}:00Z")
    )
    yield expect(fare.has_shares({p: dollars(30 * w) for p, w in weights.items()}))


def send(sender: Member, recipient: Member, amount: int, key: str, h: int) -> RecordedAction:
    return sender.pays(recipient, dollars(amount), on=saturday, id=key).recorded_by(
        sender, at=instant(f"2026-12-12 {h:02}:00Z")
    )


def both_changes() -> Steps:
    yield from booking()
    yield submits_own_change(jo, 10)
    yield submits_own_change(leo, 11)
    yield expect(
        group.has_edit_count(4),
        group.suggests(transfer(jo, maya, dollars(30)), transfer(leo, maya, dollars(60))),
    )


def both_reimburse() -> Steps:
    yield from both_changes()
    yield send(jo, maya, 30, "jo-van", 12)
    yield send(leo, maya, 60, "leo-van", 13)
    yield expect(
        group.everyone_is_settled(),
        group.has_edit_count(6),
    )


@step
def confirmed(weights: Mapping[Member, int]) -> Steps:
    yield terms.correct_to(weights=weights).recorded_by(maya, at=instant("2026-12-12 14:00Z"))
    yield expect(
        fare.has_contributions({maya: dollars(120)}),
        fare.uses_definition(terms),
    )


@scenario(id="shuttle.five_riders_after_transfers", start=family)
def case_guests_after_transfers() -> Steps:
    """Jo sends back $12 to Leo and $6 more to Maya once all five seats are accounted for."""
    yield from both_reimburse()
    yield confirmed({maya: 1, jo: 2, leo: 2}).focus_on(leo)
    yield expect(
        fare.has_shares({maya: dollars(24), jo: dollars(48), leo: dollars(48)}),
        payment("jo-van").has_amount(dollars(30)),
        payment("leo-van").has_amount(dollars(60)),
        group.suggests(transfer(jo, maya, dollars(6)), transfer(jo, leo, dollars(12))),
        leo.can_collect(dollars(12)),
    )
    yield send(jo, maya, 6, "jo-fare", 15)
    yield send(jo, leo, 12, "leo-overpayment", 16)
    yield expect(group.everyone_is_settled())


@scenario(id="shuttle.two_pledges_after_transfers", start=family)
def case_pledges_after_transfers() -> Steps:
    """With two $60 pledges Jo sends Maya $30, and Leo has nothing to collect."""
    yield from both_reimburse()
    yield confirmed(equal_shares(jo, leo)).focus_on(leo)
    yield expect(
        fare.has_shares({jo: dollars(60), leo: dollars(60)}),
        leo.is_settled(),
        group.suggests(transfer(jo, maya, dollars(30))),
    )
    yield send(jo, maya, 30, "jo-pledge", 15)
    yield expect(group.everyone_is_settled())


@scenario(id="shuttle.jo_submits_last", start=family)
def case_jo_submits_last() -> Steps:
    """Reversing the two submitted full rosters exchanges the riders' $30 and $60 shares."""
    yield from booking()
    yield submits_own_change(leo, 10)
    yield submits_own_change(jo, 11)
    yield expect(
        group.has_edit_count(4),
        group.suggests(transfer(jo, maya, dollars(60)), transfer(leo, maya, dollars(30))),
    )


@scenario(id="shuttle.agree_before_paying", start=family)
def case_confirm_headcount_before_paying() -> Steps:
    """Confirming both guests before reimbursement lets both families pay the driver’s payer once."""
    yield from both_changes()
    yield confirmed({maya: 1, jo: 2, leo: 2})
    yield expect(group.suggests(transfer(jo, maya, dollars(48)), transfer(leo, maya, dollars(48))))
    yield send(jo, maya, 48, "jo-two-seats", 15)
    yield send(leo, maya, 48, "leo-two-seats", 16)
    yield expect(group.everyone_is_settled())
