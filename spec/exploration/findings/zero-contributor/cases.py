"""Observed charge corrections after an expense includes a zero-dollar contributor."""

from casebook import (
    ActionStep,
    ExpensePayers,
    RecordedAction,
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
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Household", members=(maya, jo))
shelf = expense("shelf")
friday = day("2026-12-11")
settled_at = instant("2026-12-11 18:00Z")
corrected_at = instant("2026-12-12 10:00Z")
revised = shelf.correct_charge(dollars(48)).recorded_by(jo, at=corrected_at)


def buy_shelf(payers: ExpensePayers) -> Steps:
    yield shelf.charge(
        dollars(40), on=friday, paid_by=payers, split=equal_shares(maya, jo)
    ).recorded_by(jo, at=instant("2026-12-11 12:00Z"))
    yield jo.pays(maya, dollars(20), on=friday, id="friday-payment").recorded_by(jo, at=settled_at)
    yield expect(group.everyone_is_settled())


def after_delivery(correction: RecordedAction) -> ActionStep:
    return correction.expect(
        shelf.has_shares({maya: dollars(24), jo: dollars(24)}),
        payment("friday-payment").has_amount(dollars(20)),
        jo.owes(dollars(4)),
        group.suggests(transfer(jo, maya, dollars(4))),
    )


@scenario(id="shelf.zero_row_blocks_total_only", start=home)
def case_zero_row() -> Steps:
    """Listing Jo at $0 blocks the $48 correction until the payer amount is updated."""
    yield from buy_shelf({maya: dollars(40), jo: dollars(0)})
    yield revised.expect_rejection(
        because="Payer amounts total 4000 cents. The expense charge is 4800 cents."
    ).focus_on(jo, note="Jo’s zero-dollar entry leaves two listed payers on the receipt.")
    yield expect(
        shelf.has_contributions({maya: dollars(40), jo: dollars(0)}),
        group.has_edit_count(2),
        group.everyone_is_settled(),
    )
    yield after_delivery(
        shelf.correct_charge(dollars(48), paid_by={maya: dollars(48), jo: dollars(0)}).recorded_by(
            jo, at=corrected_at
        )
    )
    yield expect(shelf.has_contributions({maya: dollars(48), jo: dollars(0)}))


@scenario(id="shelf.single_contribution_auto_updates", start=home)
def case_omit_zero() -> Steps:
    """Leaving out the zero row lets the same total-only correction succeed."""
    yield from buy_shelf({maya: dollars(40)})
    yield after_delivery(revised).focus_on(jo)
    yield expect(shelf.has_contributions({maya: dollars(48)}))


@scenario(id="shelf.remove_zero_before_next_edit", start=home)
def case_remove_zero() -> Steps:
    """Selecting Maya as the sole payer restores automatic updates on the next correction."""
    yield from buy_shelf({maya: dollars(40), jo: dollars(0)})
    yield shelf.correct_charge(dollars(40), paid_by=maya).recorded_by(
        jo, at=instant("2026-12-12 09:59Z")
    )
    yield expect(group.everyone_is_settled())
    yield after_delivery(revised)
    yield expect(shelf.has_contributions({maya: dollars(48)}))


@scenario(id="shelf.all_zero_needs_a_payer", start=home)
def case_no_positive_payer() -> Steps:
    """When both recorded contributions are $0, a later charge has no sole payer to infer."""
    yield shelf.charge(
        dollars(0),
        on=friday,
        paid_by={maya: dollars(0), jo: dollars(0)},
        split=equal_shares(maya, jo),
    ).recorded_by(jo, at=instant("2026-12-11 12:00Z"))
    yield revised.expect_rejection(
        because="Payer amounts total 0 cents. The expense charge is 4800 cents."
    )
    yield expect(group.everyone_is_settled())
    yield shelf.correct_charge(dollars(48), paid_by=maya).recorded_by(jo, at=corrected_at)
    yield expect(group.suggests(transfer(jo, maya, dollars(24))))


card_slips = {maya: dollars(40), jo: dollars(40)}
both_zero = {maya: dollars(0), jo: dollars(0)}
original = shelf.charge(
    dollars(80), on=friday, paid_by=card_slips, split=equal_shares(maya, jo)
).recorded_by(maya, at=instant("2026-12-11 17:00Z"))
restore_total = shelf.correct_charge(dollars(80)).recorded_by(jo, at=corrected_at)
restore_cards = shelf.correct_charge(dollars(80), paid_by=card_slips).recorded_by(
    jo, at=instant("2026-12-12 10:05Z")
)
matches_slips = expect(
    shelf.has_contributions(card_slips),
    shelf.has_shares({maya: dollars(40), jo: dollars(40)}),
    group.has_payment_count(0),
    group.everyone_is_settled(),
    group.suggests(),
)


def zero_receipt(change: RecordedAction) -> Steps:
    """The members mistake a genuine receipt for a duplicate and enter a zero charge."""
    yield original
    yield matches_slips
    yield change
    yield expect(
        group.has_history(original, change),
        shelf.has_shares(both_zero),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="shelf.restore_one_row", start=home)
def case_restore_one_row() -> Steps:
    """Restoring the $80 price alone credits Maya for both card slips."""
    zero = shelf.correct_charge(dollars(0), paid_by={maya: dollars(0)}).recorded_by(
        maya, at=settled_at
    )
    yield from zero_receipt(zero)
    yield expect(shelf.has_contributions({maya: dollars(0)}))
    yield restore_total.focus_on(jo)
    yield expect(
        group.has_history(original, zero, restore_total),
        shelf.has_contributions({maya: dollars(80)}),
        shelf.has_shares({maya: dollars(40), jo: dollars(40)}),
        jo.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        group.has_payment_count(0),
        group.suggests(transfer(jo, maya, dollars(40))),
    )
    yield restore_cards
    yield matches_slips


@scenario(id="shelf.restore_two_rows", start=home)
def case_restore_two_rows() -> Steps:
    """Two zero amounts block the price-only edit. Supplying both original amounts works."""
    zero = shelf.correct_charge(dollars(0), paid_by=both_zero).recorded_by(maya, at=settled_at)
    yield from zero_receipt(zero)
    yield expect(shelf.has_contributions(both_zero))
    yield restore_total.expect_rejection(
        because="Payer amounts total 0 cents. The expense charge is 8000 cents."
    ).focus_on(jo)
    yield expect(
        group.has_history(original, zero),
        shelf.has_contributions(both_zero),
        shelf.has_shares(both_zero),
        group.everyone_is_settled(),
        group.suggests(),
    )
    yield restore_cards
    yield matches_slips
