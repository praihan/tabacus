"""Cy belongs only to Home. Jo and Maya also share a Studio Circle."""

from casebook import (
    GroupedSteps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    scenario,
    transfer,
)

maya, jo, cy = member("Maya", id=1), member("Jo", id=2), member("Cy", id=3)
circles = {
    "home": circle("Home", members=(maya, jo, cy)),
    "studio": circle("Studio", members=(maya, jo)),
}
home, studio = in_group("home"), in_group("studio")
friday, saturday = day("2026-11-06"), day("2026-11-07")
desk = maya.pays_for("desk", dollars(80), on=friday, split={jo: 1}).recorded_by(
    maya, at=instant("2026-11-06 12:30Z")
)
keyboard = jo.pays_for("keyboard", dollars(60), on=friday, split={maya: 1}).recorded_by(
    jo, at=instant("2026-11-06 13:15Z")
)
shelf = jo.pays_for("shelf", dollars(60), on=saturday, split={cy: 1}).recorded_by(
    jo, at=instant("2026-11-07 09:45Z")
)
shelf_check = expect(
    expense("shelf").has_contributions({jo: dollars(60)}),
    expense("shelf").has_shares({cy: dollars(60)}),
    cy.owes(dollars(60)),
)
studio_due = expect(
    maya.owes(dollars(60)),
    jo.can_collect(dollars(60)),
    group.has_payment_count(0),
    group.has_payment_total(dollars(0)),
    group.suggests(transfer(maya, jo, dollars(60))),
)
closed = expect(group.everyone_is_settled(), group.suggests())


def purchases() -> GroupedSteps:
    yield home(desk)
    yield studio(keyboard)
    yield home(expect(cy.is_settled(), group.suggests(transfer(jo, maya, dollars(80)))))
    yield studio(studio_due)


def difference() -> GroupedSteps:
    """Jo transfers the $20 difference once. Both consider Friday settled."""
    yield from purchases()
    sent = jo.pays(maya, dollars(20), on=friday, id="difference").recorded_by(
        jo, at=instant("2026-11-06 17:00Z")
    )
    yield home(sent.with_note("Jo and Maya agree this one transfer covers both purchases."))
    yield home(
        expect(
            group.has_history(desk, sent),
            group.has_payment_count(1),
            group.has_payment_total(dollars(20), sender=jo, recipient=maya),
            jo.owes(dollars(60)),
            maya.can_collect(dollars(60)),
            group.suggests(transfer(jo, maya, dollars(60))),
        )
    )
    yield studio(studio_due)
    yield home(shelf.focus_on(cy))
    yield home(shelf_check)
    yield home(
        expect(
            jo.is_settled(),
            maya.can_collect(dollars(60)),
            group.suggests(transfer(cy, maya, dollars(60))),
        )
    )
    yield studio(studio_due)


def studio_settled() -> GroupedSteps:
    yield studio(closed)
    yield studio(
        expect(
            group.has_payment_count(1),
            group.has_payment_total(dollars(60), sender=maya, recipient=jo),
        )
    )


@scenario(id="shelf.difference", start=circles)
def case_difference() -> GroupedSteps:
    """After Jo pays the difference, Cy's $60 goes to Maya. Jo still needs $60 in Studio."""
    yield from difference()
    yield home(
        cy.pays(maya, dollars(60), on=saturday, id="shelf-money").recorded_by(
            cy, at=instant("2026-11-07 10:00Z")
        )
    )
    yield home(closed)
    yield home(
        expect(
            group.has_payment_count(2),
            group.has_payment_total(dollars(80)),
            group.has_payment_total(dollars(60), sender=cy, recipient=maya),
            group.has_payment_count(0, recipient=jo),
        )
    )
    yield studio(studio_due)
    yield studio(
        maya.pays(jo, dollars(60), on=saturday, id="keyboard-money").recorded_by(
            maya, at=instant("2026-11-07 10:30Z")
        )
    )
    yield from studio_settled()
    yield home(closed)


@scenario(id="shelf.separate", start=circles)
def case_separate() -> GroupedSteps:
    """Jo sends $80 and Maya sends $60. Cy pays Jo directly the next day."""
    yield from purchases()
    yield home(
        jo.pays(maya, dollars(80), on=friday, id="desk-money").recorded_by(
            jo, at=instant("2026-11-06 17:00Z")
        )
    )
    yield studio(
        maya.pays(jo, dollars(60), on=friday, id="keyboard-money").recorded_by(
            maya, at=instant("2026-11-06 17:05Z")
        )
    )
    yield home(closed)
    yield home(
        expect(
            group.has_payment_count(1),
            group.has_payment_total(dollars(80), sender=jo, recipient=maya),
        )
    )
    yield from studio_settled()
    yield home(shelf.focus_on(cy))
    yield home(shelf_check)
    yield home(expect(jo.can_collect(dollars(60)), group.suggests(transfer(cy, jo, dollars(60)))))
    yield home(
        cy.pays(jo, dollars(60), on=saturday, id="shelf-money").recorded_by(
            cy, at=instant("2026-11-07 10:00Z")
        )
    )
    yield home(closed)
    yield home(
        expect(
            group.has_payment_count(2),
            group.has_payment_total(dollars(140)),
            group.has_payment_total(dollars(60), sender=cy, recipient=jo),
        )
    )
    yield from studio_settled()


@scenario(id="shelf.direct", start=circles)
def case_direct() -> GroupedSteps:
    """Jo sends $20 and Cy pays Jo directly. The two $60 suggestions return."""
    yield from difference()
    yield home(
        cy.pays(jo, dollars(60), on=saturday, id="shelf-money").recorded_by(
            cy, at=instant("2026-11-07 10:00Z")
        )
    )
    yield home(
        expect(
            group.has_payment_count(2),
            group.has_payment_total(dollars(80)),
            group.has_payment_total(dollars(60), sender=cy, recipient=jo),
            cy.is_settled(),
            jo.owes(dollars(60)),
            maya.can_collect(dollars(60)),
            group.suggests(transfer(jo, maya, dollars(60))),
        )
    )
    yield studio(studio_due)
