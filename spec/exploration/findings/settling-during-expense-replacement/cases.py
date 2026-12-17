"""Updating a settled one-off dinner using the operations exposed by Casebook."""

from casebook import (
    ActionStep,
    ExpenseSplit,
    Member,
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
    named_split,
    payment,
    scenario,
    transfer,
)

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
home = circle("House dinner", members=(maya, jo, leo))
original, replacement = expense("dinner"), expense("dinner-with-actual-guests")
terms = named_split("this-dinner")
friday, sunday = day("2026-12-11"), day("2026-12-13")
three = equal_shares(maya, jo, leo)
two = equal_shares(maya, leo)
due = (transfer(maya, jo, dollars(15)), transfer(leo, jo, dollars(15)))


def initial(split: ExpenseSplit) -> Steps:
    yield maya.pays_for(original.id, dollars(90), on=friday, split=split).recorded_by(
        maya, at=instant("2026-12-11 18:00Z")
    )
    for person in (jo, leo):
        yield person.pays(maya, dollars(30), on=friday, id=person.name).recorded_by(
            person, at=instant("2026-12-11 19:00Z")
        )
    yield expect(group.everyone_is_settled())


def zero(h: int) -> ActionStep:
    action = original.correct_charge(dollars(0)).recorded_by(
        jo, at=instant(f"2026-12-13 {h:02}:00Z")
    )
    return action.expect(original.has_shares({m: dollars(0) for m in (maya, jo, leo)}))


def recreate(h: int) -> ActionStep:
    action = maya.pays_for(replacement.id, dollars(90), on=friday, split=two).recorded_by(
        jo, at=instant(f"2026-12-13 {h:02}:00Z")
    )
    return action.expect(replacement.has_shares({maya: dollars(45), leo: dollars(45)}))


def send(sender: Member, recipient: Member, amount: int, ref: str, h: int) -> RecordedAction:
    return sender.pays(recipient, dollars(amount), on=sunday, id=ref).recorded_by(
        sender, at=instant(f"2026-12-13 {h:02}:30Z")
    )


old_transfers = expect(
    payment(jo.name).has_amount(dollars(30)),
    payment(leo.name).has_amount(dollars(30)),
)


@scenario(id="dinner.one_off_replacement_together", start=home)
def case_wait() -> Steps:
    """Completing both one-off changes first leaves Jo collecting $15 each from Maya and Leo."""
    yield from initial(three)
    yield zero(9)
    yield expect(group.suggests(transfer(maya, jo, dollars(30)), transfer(maya, leo, dollars(30))))
    yield recreate(10).focus_on(jo)
    yield old_transfers
    yield expect(
        group.suggests(*due),
        jo.can_collect(dollars(30)),
        group.has_payment_count(0, after=payment(leo.name)),
    )


@scenario(id="dinner.one_off_zero_then_settle", start=home)
def case_zero_first() -> Steps:
    """Returning both original reimbursements first sends $60 out and $45 back."""
    yield from initial(three)
    yield zero(9)
    yield expect(group.suggests(transfer(maya, jo, dollars(30)), transfer(maya, leo, dollars(30))))
    for person in (jo, leo):
        yield send(maya, person, 30, f"return-{person.name}", 9)
    yield expect(group.everyone_is_settled())
    yield recreate(10).focus_on(jo)
    yield expect(group.suggests(transfer(leo, maya, dollars(45))))
    yield send(leo, maya, 45, "leo-final", 10)
    yield old_transfers
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(3, after=payment(leo.name)),
        group.has_payment_total(dollars(105), after=payment(leo.name)),
    )


@scenario(id="dinner.one_off_reenter_then_settle", start=home)
def case_replace_first() -> Steps:
    """Entering the replacement before clearing the original still moves $105."""
    yield from initial(three)
    yield recreate(9)
    yield expect(group.suggests(transfer(leo, maya, dollars(45))))
    yield send(leo, maya, 45, "leo-final", 9)
    yield expect(group.everyone_is_settled())
    yield zero(10)
    yield expect(group.suggests(transfer(maya, jo, dollars(30)), transfer(maya, leo, dollars(30))))
    for person in (jo, leo):
        yield send(maya, person, 30, f"return-{person.name}", 10)
    yield old_transfers
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(3, after=payment(leo.name)),
        group.has_payment_total(dollars(105), after=payment(leo.name)),
    )


@scenario(id="dinner.isolated_named_terms_correct_in_place", start=home)
def case_named_control() -> Steps:
    """An agreement used only for this dinner keeps the original $90 receipt and both payments."""
    only = terms.definition("friday")
    yield only.starts_on(friday, weights=three).recorded_by(maya, at=instant("2026-12-11 17:00Z"))
    yield from initial(terms)
    yield only.correct_to(weights=two).recorded_by(jo, at=instant("2026-12-13 09:00Z"))
    yield expect(
        original.has_contributions({maya: dollars(90)}),
        original.has_shares({maya: dollars(45), leo: dollars(45)}),
    )
    yield old_transfers
    yield expect(
        group.suggests(*due),
        jo.can_collect(dollars(30)),
        group.has_payment_count(0, after=payment(leo.name)),
    )
