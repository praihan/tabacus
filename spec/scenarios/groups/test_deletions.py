"""Deleting a specific entry removes its effect while preserving its ID and history.

Related design

- [Deletions](../../design/ledger.md#deletions)
- [Identity](../../design/ledger.md#entry-identity)
- [Permissions](../../design/ledger.md#who-can-change-the-ledger)
- [Duplicate payments](../../design/payments.md#duplicates)
- [Debt forgiveness](../../design/payments.md#debt-forgiveness)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

home = circle("Home", members=(maya, jo))
sam = member("Sam", id=3)
saturday = day("2026-10-10")
noon = instant("2026-10-10 12:00Z")
later = instant("2026-10-11 12:00Z")
fare = expense("fare")
bill = maya.pays_for(fare.id, dollars(20), on=saturday, split={jo: 1}).recorded_by(maya, at=noon)
cash = payment("cash")
paid = jo.pays(maya, dollars(20), on=saturday, id=cash.id).recorded_by(jo, at=noon)


@scenario(id="groups.delete_duplicate_payment", start=home)
def case_delete_duplicate_payment() -> Steps:
    """Deleting the first copy of a cash payment leaves the second copy in full."""
    yield bill
    yield paid
    copy = jo.pays(maya, dollars(20), on=saturday, id="copy").recorded_by(maya, at=later)
    yield copy
    yield expect(group.has_payment_count(2), jo.can_collect(dollars(20)))
    yield (
        cash.delete()
        .recorded_by(sam, at=later)
        .expect_rejection(because="The editor must belong to the circle.")
    )
    removal = cash.delete().recorded_by(maya, at=later)
    yield removal.focus_on(jo)
    for draft in (cash.delete(), cash.correct(dollars(10))):
        yield draft.recorded_by(jo, at=later).expect_rejection(
            because="Payment 'cash' does not exist in this circle."
        )
    yield paid.expect_rejection(because="Duplicate payment ID in this circle.")
    yield expect(
        group.has_history(bill, paid, copy, removal),
        cash.is_deleted(),
        payment("copy").has_applied_amount(dollars(20)),
        group.has_payment_count(1),
        group.has_payment_total(dollars(20)),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="groups.delete_corrected_fare", start=home)
def case_delete_corrected_fare() -> Steps:
    """Jo removes a mistaken fare after paying Maya. The $20 payment still counts."""
    listed = maya.pays_for(fare.id, dollars(30), on=saturday, split={jo: 1}).recorded_by(
        maya, at=noon
    )
    yield listed
    fix = fare.correct(dollars(20)).recorded_by(maya, at=noon)
    yield fix
    yield paid
    yield expect(group.everyone_is_settled())
    removal = fare.delete().recorded_by(jo, at=later)
    yield removal.focus_on(jo)
    yield bill.expect_rejection(because="Duplicate expense ID in this circle.")
    for draft in (fare.delete(), fare.correct(dollars(10))):
        yield draft.recorded_by(jo, at=later).expect_rejection(
            because="Expense 'fare' does not exist in this circle."
        )
    yield expect(
        group.has_history(listed, fix, paid, removal),
        fare.is_deleted(),
        cash.has_applied_amount(dollars(20)),
        jo.can_collect(dollars(20)),
        maya.owes(dollars(20)),
        group.suggests(suggested_payment(maya, jo, dollars(20))),
    )


@scenario(id="groups.delete_forgiveness", start=home)
def case_delete_forgiveness() -> Steps:
    """Deleting a corrected forgiveness restores the full $20 debt."""
    yield bill
    gift = payment("gift")
    original = maya.forgives(jo, dollars(15), on=saturday, id=gift.id).recorded_by(maya, at=noon)
    yield original
    fix = gift.correct(dollars(20)).recorded_by(jo, at=noon)
    yield fix
    yield expect(group.everyone_is_settled())
    removal = gift.delete().recorded_by(maya, at=later)
    yield removal
    yield expect(
        gift.is_deleted(),
        group.has_history(bill, original, fix, removal),
        group.has_payment_count(0),
        group.has_payment_total(dollars(0)),
        maya.can_collect(dollars(20)),
        jo.owes(dollars(20)),
    )
