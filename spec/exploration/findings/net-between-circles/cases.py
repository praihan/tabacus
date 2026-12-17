"""Observed balances when two people send the difference between separate Circle debts."""

from casebook import (
    GroupedSteps,
    Steps,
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
home = circle("Home", members=(maya, jo))
studio = circle("Studio", members=(maya, jo))
both = {"home": home, "studio": studio}
at_home, at_studio = in_group("home"), in_group("studio")
friday, saturday = day("2026-12-11"), day("2026-12-12")
lamp = maya.pays_for("lamp", dollars(70), on=friday, split={jo: 1}).recorded_by(
    maya, at=instant("2026-12-11 10:00Z")
)
mic = jo.pays_for("microphone", dollars(50), on=friday, split={maya: 1}).recorded_by(
    jo, at=instant("2026-12-11 11:00Z")
)
net = jo.pays(maya, dollars(20), on=saturday, id="difference").recorded_by(
    jo, at=instant("2026-12-12 12:00Z")
)


@scenario(id="circles.pay_the_difference", start=both)
def case_pay_difference() -> GroupedSteps:
    """Recording Jo's $20 in Home leaves $50 due in each direction."""
    yield at_home(lamp)
    yield at_studio(mic)
    yield at_home(net.focus_on(jo))
    yield at_home(
        expect(
            payment("difference").has_amount(dollars(20)),
            jo.owes(dollars(50)),
            group.suggests(transfer(jo, maya, dollars(50))),
        )
    )
    yield at_studio(
        expect(jo.can_collect(dollars(50)), group.suggests(transfer(maya, jo, dollars(50))))
    )
    yield at_home(
        jo.pays(maya, dollars(50), on=saturday, id="lamp-rest").recorded_by(
            jo, at=instant("2026-12-12 13:00Z")
        )
    )
    yield at_studio(
        maya.pays(jo, dollars(50), on=saturday, id="mic-rest").recorded_by(
            maya, at=instant("2026-12-12 14:00Z")
        )
    )
    yield at_home(expect(group.everyone_is_settled()))
    yield at_studio(expect(group.everyone_is_settled()))


@scenario(id="circles.difference_in_one_circle", start=home)
def case_one_circle() -> Steps:
    """With both receipts in one Circle, the same $20 settles both members."""
    yield lamp
    yield mic
    yield expect(group.suggests(transfer(jo, maya, dollars(20))))
    yield net.focus_on(jo)
    yield expect(group.everyone_is_settled())


@scenario(id="circles.one_bank_transfer_two_portions", start=both)
def case_two_portions() -> GroupedSteps:
    """Jo can apply $70 to Home and $50 to Studio when she owes both amounts to Maya."""
    yield at_home(lamp)
    yield at_studio(
        maya.pays_for("microphone", dollars(50), on=friday, split={jo: 1}).recorded_by(
            maya, at=instant("2026-12-11 11:00Z")
        )
    )
    for scope, amount in ((at_home, 70), (at_studio, 50)):
        yield scope(
            jo.pays(maya, dollars(amount), on=saturday, id="reimbursement").recorded_by(
                jo, at=instant("2026-12-12 12:00Z")
            )
        )
        yield scope(
            expect(
                payment("reimbursement").has_amount(dollars(amount)),
                group.everyone_is_settled(),
            )
        )
