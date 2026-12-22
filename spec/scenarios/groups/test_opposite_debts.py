"""The same people can share expenses in two Circles. Each Circle keeps its own entries and balances.

Related design

- [Independent group balances](../../design/groups.md#group-independence)
- [Recording payments across groups](../../design/payments.md#recording)
- [Member identity](../../design/groups.md#identity)
- [Settlement ties](../../design/settlement.md#ties)
"""

from casebook import (
    GroupedSteps,
    PaymentKind,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(
    id="groups.opposite_debts_settle_separately",
    start={
        "home": circle("Home", members=(maya, jo)),
        "studio": circle("Studio", members=(maya, jo)),
    },
)
def case_opposite_debts_settle_separately() -> GroupedSteps:
    """Jo settles Home, and Maya's later payment in Studio leaves Home settled."""
    home = in_group("home")
    studio = in_group("studio")

    utilities = named_split("utilities")
    yield home(
        utilities.definition("september")
        .starts_on(day("2026-09-01"), weights=equal_weights(maya, jo))
        .recorded_by(maya, at=instant("2026-09-01 09:00Z"))
    )
    yield home(
        maya.pays_for(
            "electricity", dollars(80), on=day("2026-09-10"), split=utilities
        ).recorded_by(maya, at=instant("2026-09-10 18:00Z"))
    )
    yield home(expect(jo.owes(dollars(40))))

    supplies = named_split("supplies")
    yield studio(
        supplies.definition("september")
        .starts_on(day("2026-09-01"), weights=equal_weights(maya, jo))
        .recorded_by(jo, at=instant("2026-09-01 10:00Z"))
    )
    yield studio(
        jo.pays_for("paint", dollars(80), on=day("2026-09-11"), split=supplies).recorded_by(
            jo, at=instant("2026-09-11 18:00Z")
        )
    )
    yield studio(expect(maya.owes(dollars(40))))

    yield home(
        jo.pays(maya, dollars(40), on=day("2026-09-12"), id="utilities-payment").recorded_by(
            jo, at=instant("2026-09-12 12:00Z")
        )
    )
    yield home(expect(group.everyone_is_settled()))
    yield studio(expect(maya.owes(dollars(40))))

    yield studio(
        maya.pays(jo, dollars(10), on=day("2026-09-13"), id="supplies-payment").recorded_by(
            maya, at=instant("2026-09-13 12:00Z")
        )
    )
    yield studio(
        expect(
            maya.owes(dollars(30)),
            jo.can_collect(dollars(30)),
        )
    )
    yield home(expect(group.everyone_is_settled()))


@scenario(
    id="groups.offset_opposite_debts",
    start={
        "home": circle("Home", members=(maya, jo)),
        "studio": circle("Studio", members=(maya, jo)),
    },
)
def case_offset_opposite_debts() -> GroupedSteps:
    """Jo sends Maya $20 and they agree to settle both purchases.

    Jo owes Maya $80 for a desk. Maya owes Jo $60 for a keyboard.
    Each Circle records the full amount they agree to count as paid.
    """
    home, studio = in_group("home"), in_group("studio")
    friday, noon = day("2026-11-06"), instant("2026-11-06 12:00Z")
    desk = maya.pays_for("desk", dollars(80), on=friday, split={jo: 1}).recorded_by(maya, at=noon)
    keyboard = jo.pays_for("keyboard", dollars(60), on=friday, split={maya: 1}).recorded_by(
        jo, at=noon
    )
    yield home(desk)
    yield studio(keyboard)
    yield home(expect(jo.owes(dollars(80))))
    yield studio(expect(maya.owes(dollars(60))))

    note = "Settled against the keyboard in Studio."
    yield home(
        jo.pays(maya, dollars(80), on=friday, id="desk-money", note=note).recorded_by(jo, at=noon)
    )
    yield home(
        expect(
            payment("desk-money").has_kind(PaymentKind.ORDINARY),
            payment("desk-money").has_note(note),
            group.has_payment_total(dollars(80), sender=jo, recipient=maya),
            group.everyone_is_settled(),
        )
    )

    # Recording the payment in Home leaves Studio unchanged.
    yield studio(expect(maya.owes(dollars(60)), group.has_payment_count(0)))
    yield studio(
        maya.pays(jo, dollars(60), on=friday, id="keyboard-money").recorded_by(jo, at=noon)
    )
    yield studio(
        expect(
            payment("keyboard-money").has_kind(PaymentKind.ORDINARY),
            payment("keyboard-money").has_note(None),
            group.has_payment_total(dollars(60), sender=maya, recipient=jo),
            group.everyone_is_settled(),
        )
    )
    yield home(expect(group.everyone_is_settled(), group.has_payment_count(1)))


@scenario(
    id="groups.same_expense_id_in_two_circles",
    start={
        "home": circle("Home", members=(maya, jo)),
        "studio": circle("Studio", members=(maya, jo)),
    },
)
def case_two_receipts_named_paint() -> GroupedSteps:
    """Correcting Home's paint receipt leaves Studio's receipt with the same ID intact."""
    home, studio = in_group("home"), in_group("studio")
    paint = expense("paint")
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    yield home(
        maya.pays_for(paint.id, dollars(20), on=saturday, split={jo: 1}).recorded_by(maya, at=noon)
    )
    yield studio(
        jo.pays_for(paint.id, dollars(50), on=saturday, split={maya: 1}).recorded_by(jo, at=noon)
    )

    yield home(paint.correct(dollars(12)).recorded_by(jo, at=instant("2026-11-07 18:00Z")))
    yield home(
        expect(
            paint.has_shares({jo: dollars(12)}),
            jo.owes(dollars(12)),
        )
    )
    yield studio(
        expect(
            paint.has_shares({maya: dollars(50)}),
            maya.owes(dollars(50)),
        )
    )


sam, ada = member("Sam", id=1), member("Ada", id=2)
court_jo, court_lee = member("Jo", id=3), member("Lee", id=4)
quiz_lee, quiz_jo = member("Lee", id=3), member("Jo", id=4)
tennis = circle("Tennis", members=(sam, ada, court_jo, court_lee))
trivia = circle("Trivia", members=(sam, ada, quiz_jo, quiz_lee))


@scenario(id="groups.local_recipient_order", start={"court": tennis, "quiz": trivia})
def case_local_recipient_order() -> GroupedSteps:
    """Sam owes $30 in each Circle and should pay Jo at Tennis and Lee at Trivia.

    Jo and Lee each cover half of both bills. All four
    friends share each bill equally. Jo has the lower ID at Tennis
    and Lee has the lower ID at Trivia.
    """
    court, quiz = in_group("court"), in_group("quiz")
    saturday = day("2026-10-10")
    yield court(
        expense("booking")
        .costs(
            dollars(120),
            on=saturday,
            contributions={court_jo: dollars(60), court_lee: dollars(60)},
            split=equal_weights(sam, ada, court_jo, court_lee),
        )
        .recorded_by(sam, at=instant("2026-10-10 10:00Z"))
    )
    tennis_plan = expect(
        sam.owes(dollars(30)),
        ada.owes(dollars(30)),
        court_jo.can_collect(dollars(30)),
        court_lee.can_collect(dollars(30)),
        group.suggests(
            suggested_payment(sam, court_jo, dollars(30)),
            suggested_payment(ada, court_lee, dollars(30)),
        ),
    )
    yield court(tennis_plan)

    yield quiz(
        expense("supper")
        .costs(
            dollars(120),
            on=saturday,
            contributions={quiz_jo: dollars(60), quiz_lee: dollars(60)},
            split=equal_weights(sam, ada, quiz_jo, quiz_lee),
        )
        .recorded_by(sam, at=instant("2026-10-10 21:00Z"))
        .focus_on(sam)
    )
    yield quiz(
        expect(
            sam.owes(dollars(30)),
            ada.owes(dollars(30)),
            quiz_jo.can_collect(dollars(30)),
            quiz_lee.can_collect(dollars(30)),
            group.suggests(
                suggested_payment(sam, quiz_lee, dollars(30)),
                suggested_payment(ada, quiz_jo, dollars(30)),
            ),
        )
    )
    yield court(tennis_plan)
