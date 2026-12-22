"""Moving or removing an agreement changes which terms cover past bills.

Related design

- [Changing a definition](../../design/splits.md#changes)
- [Recalculation limit](../../design/splits.md#recalculation-limit)
- [Deletions](../../design/ledger.md#deletions)
- [Settled balances](../../design/balances.md#corrections)
"""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    named_split,
    payment,
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo, maya

home = circle("Home", members=(maya, jo))
rent = named_split("rent")
first = rent.definition("first")
second = rent.definition("second")
equal = equal_weights(maya, jo)
september = day("2026-09-01")
october = day("2026-10-01")
mid_month = day("2026-10-15")
november = day("2026-11-01")
noon = instant("2026-11-01 12:00Z")
later = instant("2026-11-02 12:00Z")
original = first.starts_on(september, weights={maya: 3, jo: 2}).recorded_by(maya, at=noon)
renewal = second.starts_on(october, weights=equal).recorded_by(jo, at=noon)


@scenario(id="splits.move_settled_agreement", start=home)
def case_move_settled_agreement() -> Steps:
    """Moving the 50/50 agreement two weeks later gives Jo $10 back on a settled bill."""
    yield original
    yield renewal
    bill = expense("deposit")
    yield maya.pays_for(bill.id, dollars(100), on=october, split=rent).recorded_by(maya, at=noon)
    yield jo.pays(maya, dollars(40), on=october, id="cash").recorded_by(jo, at=noon)
    yield maya.forgives(jo, dollars(10), on=october, id="gift").recorded_by(maya, at=noon)
    yield expect(group.everyone_is_settled(), bill.uses_definition(second))
    yield second.correct(on=mid_month).recorded_by(maya, at=later).focus_on(jo)
    yield expect(
        bill.uses_definition(first),
        bill.has_shares({maya: dollars(60), jo: dollars(40)}),
        payment("cash").has_applied_amount(dollars(40)),
        payment("gift").has_applied_amount(dollars(10)),
        jo.can_collect(dollars(10)),
        maya.owes(dollars(10)),
    )
    boundary = expense("keys")
    yield maya.pays_for(boundary.id, dollars(20), on=mid_month, split=rent).recorded_by(
        jo, at=later
    )
    yield expect(boundary.uses_definition(second), group.everyone_is_settled())
    yield second.delete().recorded_by(jo, at=later)
    yield expect(
        second.is_deleted(),
        bill.uses_definition(first),
        boundary.uses_definition(first),
        jo.can_collect(dollars(2)),
        group.has_payment_total(dollars(50)),
    )


@scenario(id="splits.move_across_renewal", start=home)
def case_move_across_renewal() -> Steps:
    """An agreement moves across another renewal. Bills at both ends switch definitions."""
    yield original
    yield renewal
    third = rent.definition("third")
    agreement = third.starts_on(november, weights={jo: 1}).recorded_by(jo, at=noon)
    yield agreement
    early = day("2026-09-15")
    bills = [
        maya.pays_for(key, dollars(100), on=date, split=rent).recorded_by(maya, at=noon)
        for key, date in (("early", early), ("middle", october), ("late", november))
    ]
    yield from bills
    yield (
        third.correct(on=october, weights={maya: 1})
        .recorded_by(jo, at=later)
        .expect_rejection(because="Duplicate split and date in this circle.")
    )
    yield expect(group.has_edit_count(6), jo.owes(dollars(190)))
    move = third.correct(on=early, weights={maya: 3, jo: 1}).recorded_by(jo, at=later)
    yield move
    yield expect(
        group.has_history(original, renewal, agreement, *bills, move),
        expense("early").uses_definition(third),
        expense("early").has_shares({maya: dollars(75), jo: dollars(25)}),
        expense("middle").uses_definition(second),
        expense("late").uses_definition(second),
        jo.owes(dollars(125)),
    )


@scenario(id="splits.keep_bills_covered", start=home)
def case_keep_bills_covered() -> Steps:
    """The earliest agreement can go only once both September bills are removed."""
    yield original
    yield renewal
    bills = [
        maya.pays_for(key, dollars(50), on=september, split=rent).recorded_by(jo, at=noon)
        for key in ("deposit", "keys")
    ]
    yield from bills
    yield (
        first.correct()
        .recorded_by(jo, at=later)
        .expect_rejection(because="A definition correction needs a date or weights.")
    )
    for draft in (first.correct(on=mid_month, weights=equal), first.delete()):
        yield draft.recorded_by(jo, at=later).expect_rejection(
            because="Split 'rent' would have no applicable definition for expenses: 'deposit', 'keys'."
        )
    yield expect(group.has_history(original, renewal, *bills), jo.owes(dollars(40)))
    removals = [expense(key).delete().recorded_by(maya, at=later) for key in ("deposit", "keys")]
    yield from removals
    other = named_split("parking").definition("first")
    yield (
        other.delete()
        .recorded_by(jo, at=later)
        .expect_rejection(because="Split 'parking' has no definition 'first'.")
    )
    deletion = first.delete().recorded_by(jo, at=later)
    yield deletion
    for draft in (first.correct(on=september), first.delete()):
        yield draft.recorded_by(jo, at=later).expect_rejection(
            because="Split 'rent' has no definition 'first'."
        )
    yield original.expect_rejection(because="Duplicate definition ID in this circle.")
    yield expect(
        group.has_history(original, renewal, *bills, *removals, deletion),
        first.is_deleted(),
        group.everyone_is_settled(),
    )


@scenario(id="splits.move_and_delete_limit", start=home)
def case_move_and_delete_limit() -> Steps:
    """Moving or deleting identical terms can switch 1,000 fees, but not 1,001."""
    fees = named_split("fees")
    base = fees.definition("base")
    new = fees.definition("new")
    yield base.starts_on(september, weights=equal).recorded_by(maya, at=noon)
    yield new.starts_on(october, weights=equal).recorded_by(maya, at=noon)
    for i in range(1_001):
        date = day("2026-10-10") if i < 1_000 else mid_month
        yield maya.pays_for(f"fee-{i}", cents(1), on=date, split=fees).recorded_by(maya, at=noon)

    # Keeping the same definition and proportions affects none of the 1,001 fees.
    yield new.correct(on=day("2026-10-02")).recorded_by(jo, at=later)
    # On October 15 the last fee keeps its definition but changes proportions.
    combined = new.correct(on=mid_month, weights={maya: 3, jo: 1})
    move = new.correct(on=november)
    for draft in (move, new.delete(), combined):
        yield draft.recorded_by(jo, at=later).expect_rejection(
            because="A named split change cannot affect more than 1,000 expenses."
        )
    early = expense("fee-1")
    last = expense("fee-1000")
    yield expect(group.has_edit_count(1_004), early.uses_definition(new), last.uses_definition(new))

    yield expense("fee-0").delete().recorded_by(maya, at=later)
    yield combined.recorded_by(jo, at=later)
    yield expect(early.uses_definition(base), last.uses_definition(new))
    yield new.correct(on=october, weights=equal).recorded_by(maya, at=later)
    yield move.recorded_by(jo, at=later)
    yield expect(early.uses_definition(base), last.uses_definition(base))
    yield new.correct(on=october).recorded_by(jo, at=later)
    yield expect(early.uses_definition(new), last.uses_definition(new))
    yield new.delete().recorded_by(jo, at=later)
    yield expect(
        new.is_deleted(),
        early.uses_definition(base),
        last.uses_definition(base),
        last.has_shares({maya: cents(1), jo: cents(0)}),
        group.everyone_is_settled(),
    )
