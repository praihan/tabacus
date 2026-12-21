"""Compare applying a deposit twice with recording the intended portion in each Circle."""

from casebook import (
    GroupedSteps,
    circle,
    day,
    dollars,
    expect,
    group,
    in_group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
accounts = {
    "home": circle("Home", members=(maya, jo)),
    "studio": circle("Studio", members=(maya, jo)),
}
home, studio = in_group("home"), in_group("studio")
thursday, friday, saturday = (day(f"2026-12-{d}") for d in (10, 11, 12))
lamp = maya.pays_for("lamp", dollars(60), on=thursday, split={jo: 1}).recorded_by(
    maya, at=instant("2026-12-10 09:00Z")
)
mic = maya.pays_for("microphone", dollars(60), on=thursday, split={jo: 1}).recorded_by(
    maya, at=instant("2026-12-10 10:00Z")
)
lamp_payment = jo.pays(maya, dollars(60), on=friday, id="lamp-payment").recorded_by(
    jo, at=instant("2026-12-11 12:00Z")
)
deposit = jo.pays(maya, dollars(60), on=friday, id="deposit").recorded_by(
    maya, at=instant("2026-12-11 12:05Z")
)
mic_payment = jo.pays(maya, dollars(60), on=saturday, id="mic-payment").recorded_by(
    jo, at=instant("2026-12-12 10:00Z")
)


def purchases() -> GroupedSteps:
    """Each purchase leaves Jo owing Maya $60 in its own Circle."""
    yield home(lamp)
    yield studio(mic)
    yield home(expect(group.suggests(transfer(jo, maya, dollars(60)))))
    yield studio(expect(group.suggests(transfer(jo, maya, dollars(60)))))


def lamp_reimbursed() -> GroupedSteps:
    """Home records $60 while Studio still shows the full microphone price due."""
    yield from purchases()
    yield home(lamp_payment)
    yield home(
        expect(
            payment("lamp-payment").was_recorded_by(jo),
            payment("lamp-payment").was_paid_on(friday),
            group.everyone_is_settled(),
        )
    )
    yield studio(expect(group.suggests(transfer(jo, maya, dollars(60)))))


def check_friday() -> GroupedSteps:
    """Both the duplicate and the intentional portions have these exact records."""
    for select, purchase, paid in ((home, lamp, lamp_payment), (studio, mic, deposit)):
        yield select(
            expect(
                group.has_history(purchase, paid),
                group.has_payment_count(1),
                group.has_payment_total(dollars(60), sender=jo, recipient=maya),
                group.everyone_is_settled(),
                group.suggests(),
            )
        )


@scenario(id="two_accounts.return_undoes_second_payment", start=accounts)
def case_friday_deposit_counted_twice() -> GroupedSteps:
    """Both Circles show settled again after Maya sends the second $60 straight back."""
    yield from lamp_reimbursed()
    yield studio(deposit)
    yield from check_friday()
    yield studio(
        expect(
            payment("deposit").was_recorded_by(maya),
            payment("deposit").was_paid_on(friday),
            group.everyone_is_settled(),
        )
    )
    yield home(expect(group.everyone_is_settled()))

    yield studio(mic_payment.focus_on(maya))
    yield studio(
        expect(
            payment("mic-payment").was_paid_on(saturday),
            group.has_history(mic, deposit, mic_payment),
            maya.owes(dollars(60)),
            group.suggests(transfer(maya, jo, dollars(60))),
        )
    )
    yield home(expect(group.everyone_is_settled()))

    returned = maya.pays(jo, dollars(60), on=saturday, id="return").recorded_by(
        maya, at=instant("2026-12-12 11:00Z")
    )
    yield studio(returned)
    yield studio(
        expect(
            group.has_history(mic, deposit, mic_payment, returned),
            group.has_payment_total(dollars(60), sender=maya, recipient=jo),
            group.everyone_is_settled(),
        )
    )
    yield home(
        expect(
            group.has_history(lamp, lamp_payment),
            group.everyone_is_settled(),
        )
    )


@scenario(id="two_accounts.confirm_before_recording", start=accounts)
def case_check_first_deposit() -> GroupedSteps:
    """Counting Friday only in Home lets Saturday settle Studio with no return."""
    yield from lamp_reimbursed()
    yield studio(mic_payment.focus_on(maya))
    yield studio(
        expect(
            payment("mic-payment").was_paid_on(saturday),
            group.has_history(mic, mic_payment),
            group.has_payment_count(0, sender=maya),
            group.everyone_is_settled(),
            group.suggests(),
        )
    )
    yield home(
        expect(
            group.has_history(lamp, lamp_payment),
            group.everyone_is_settled(),
        )
    )


@scenario(id="two_accounts.same_payment_id_is_local", start=accounts)
def case_matching_local_ids() -> GroupedSteps:
    """The same payment ID is rejected in Home and accepted in Studio."""
    yield from lamp_reimbursed()
    matching_id = jo.pays(maya, dollars(60), on=friday, id="lamp-payment").recorded_by(
        maya, at=instant("2026-12-11 12:05Z")
    )
    yield home(matching_id.expect_rejection(because="Duplicate payment ID in this circle."))
    yield home(expect(group.has_history(lamp, lamp_payment)))
    yield studio(matching_id)
    yield studio(
        expect(
            group.has_history(mic, matching_id),
            payment("lamp-payment").was_recorded_by(maya),
        )
    )
    yield home(expect(payment("lamp-payment").was_recorded_by(jo)))
    yield studio(expect(group.everyone_is_settled()))
    yield home(expect(group.everyone_is_settled()))


@scenario(id="two_accounts.intended_portions", start=accounts)
def case_intended_portions() -> GroupedSteps:
    """One $120 bank transfer covers both purchases. Each Circle records its own $60."""
    yield from lamp_reimbursed()
    yield studio(deposit.focus_on(jo, note="The friends earmarked $60 of the $120 for Studio."))
    yield from check_friday()


@scenario(id="two_accounts.entire_amount_at_home", start=accounts)
def case_entire_amount_at_home() -> GroupedSteps:
    """Posting the entire $120 in Home leaves two opposing $60 suggestions."""
    yield from purchases()
    entire = jo.pays(maya, dollars(120), on=friday, id="lamp-payment").recorded_by(
        jo, at=instant("2026-12-11 12:00Z")
    )
    yield home(entire.focus_on(jo))
    yield home(
        expect(
            group.has_history(lamp, entire),
            group.has_payment_count(1),
            group.has_payment_total(dollars(120), sender=jo, recipient=maya),
            jo.can_collect(dollars(60)),
            maya.owes(dollars(60)),
            group.suggests(transfer(maya, jo, dollars(60))),
        )
    )
    yield studio(
        expect(
            group.has_history(mic),
            group.has_payment_count(0),
            group.has_payment_total(dollars(0)),
            maya.can_collect(dollars(60)),
            jo.owes(dollars(60)),
            group.suggests(transfer(jo, maya, dollars(60))),
        )
    )


# Friday’s bank receipts show $120 and $60. Jo logs both halves of the
# first transfer. One of Maya’s entries repeats a half of that transfer.
jo_entry = jo.pays(maya, dollars(60), on=friday, id="jo").recorded_by(
    jo, at=instant("2026-12-11 18:00Z")
)
maya_entry = jo.pays(maya, dollars(60), on=friday, id="maya").recorded_by(
    maya, at=instant("2026-12-11 18:10Z")
)
parts = maya.pays_for("bulbs", dollars(30), on=saturday, split={jo: 1}).recorded_by(
    maya, at=instant("2026-12-12 13:00Z")
)
cable = maya.pays_for("cable", dollars(30), on=saturday, split={jo: 1}).recorded_by(
    maya, at=instant("2026-12-12 13:01Z")
)
both_entries = expect(
    group.has_payment_count(2),
    group.has_payment_total(dollars(120), sender=jo, recipient=maya),
    jo.can_collect(dollars(30)),
    group.suggests(transfer(maya, jo, dollars(30))),
)
one_entry = expect(
    group.has_payment_count(1),
    group.has_payment_total(dollars(60), sender=jo, recipient=maya),
    jo.owes(dollars(30)),
    group.suggests(transfer(jo, maya, dollars(30))),
)


def shared_receipt() -> GroupedSteps:
    yield from purchases()
    for select in (home, studio):
        yield select(jo_entry)
        yield select(expect(group.everyone_is_settled(), group.suggests()))


@scenario(id="receipts.four_entries", start=accounts)
def case_four_entries() -> GroupedSteps:
    """The bank moved $180. Two $60 entries in each Circle give Jo $240 of credit for payments."""
    yield from shared_receipt()
    yield home(maya_entry)
    yield studio(
        maya_entry.focus_on(
            jo, note="Only one of Maya’s two entries represents the separate $60 transfer."
        )
    )
    for select, purchase, extra in ((home, lamp, parts), (studio, mic, cable)):
        yield select(extra)
        yield select(expect(group.has_history(purchase, jo_entry, maya_entry, extra)))
        yield select(both_entries)


@scenario(id="receipts.extra_at_home", start=accounts)
def case_extra_at_home() -> GroupedSteps:
    """The separate $60 advance is for Home. Jo collects $30 there and owes $30 in Studio."""
    yield from shared_receipt()
    yield home(maya_entry)
    yield home(parts.focus_on(jo))
    yield studio(cable)
    yield home(expect(group.has_history(lamp, jo_entry, maya_entry, parts)))
    yield home(both_entries)
    yield studio(expect(group.has_history(mic, jo_entry, cable)))
    yield studio(one_entry)


@scenario(id="receipts.extra_at_studio", start=accounts)
def case_extra_at_studio() -> GroupedSteps:
    """The separate $60 advance is for Studio. Both $30 payments reverse."""
    yield from shared_receipt()
    yield studio(maya_entry)
    yield home(parts.focus_on(jo))
    yield studio(cable)
    yield home(expect(group.has_history(lamp, jo_entry, parts)))
    yield home(one_entry)
    yield studio(expect(group.has_history(mic, jo_entry, maya_entry, cable)))
    yield studio(both_entries)


@scenario(id="two_accounts.unequal_portions", start=accounts)
def case_unequal_portions() -> GroupedSteps:
    """Jo sends $100. Home counts $60, Studio counts $40 and Jo owes $20 in Studio.

    The friends agree which portions to apply. They reuse the same
    payment ID in each Circle and enter their portions separately.
    """
    yield from purchases()
    bank = payment("friday")
    noon, later = instant("2026-12-11 12:00Z"), instant("2026-12-11 12:05Z")
    for_lamp = jo.pays(maya, dollars(60), on=friday, id=bank.id).recorded_by(jo, at=noon)
    for_mic = jo.pays(maya, dollars(40), on=friday, id=bank.id).recorded_by(maya, at=later)
    lamp_paid = expect(
        bank.was_recorded_by(jo, at=noon),
        group.has_payment_count(1),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        group.everyone_is_settled(),
        group.suggests(),
    )
    yield home(for_lamp)
    yield home(lamp_paid)
    yield studio(
        expect(group.has_payment_count(0), group.suggests(transfer(jo, maya, dollars(60))))
    )

    yield studio(for_mic.focus_on(jo))
    yield studio(
        expect(
            bank.was_recorded_by(maya, at=later),
            group.has_payment_count(1),
            group.has_payment_total(dollars(40), sender=jo, recipient=maya),
            jo.owes(dollars(20)),
            maya.can_collect(dollars(20)),
            group.suggests(transfer(jo, maya, dollars(20))),
        )
    )
    yield home(lamp_paid)
