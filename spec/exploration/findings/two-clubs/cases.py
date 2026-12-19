"""One partial payment can let the same $50 settle two separate Circles."""

from casebook import (
    GroupedSteps,
    cents,
    circle,
    day,
    equal_shares,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    scenario,
    transfer,
)

ada, bo = member("Ada", id=1), member("Bo", id=2)
band_dee, band_cal = member("Dee", id=3), member("Cal", id=4)
robot_cal, robot_dee = member("Cal", id=3), member("Dee", id=4)
clubs = {
    "band": circle("Band", members=(ada, bo, band_dee, band_cal)),
    "robotics": circle("Robotics", members=(ada, bo, robot_cal, robot_dee)),
}
band, robotics = in_group("band"), in_group("robotics")
saturday = day("2026-12-12")
noon = instant("2026-12-12 12:00Z")
price, half, other = cents(9999), cents(5000), cents(4999)
prints, parts = expense("prints"), expense("parts")
bo_to_dee = transfer(bo, band_dee, other)
dee_to_bo = transfer(robot_dee, bo, other)
cal_to_ada = transfer(robot_cal, ada, half)
robot_plan = expect(group.suggests(cal_to_ada, dee_to_bo), group.has_payment_count(0))
last = robot_cal.pays(ada, half, on=saturday, id="cal").recorded_by(robot_cal, at=noon)


def opening(first: int) -> GroupedSteps:
    """Only Ada has $50 available. Everyone can spend money immediately on receipt."""
    yield band(
        prints.charge(
            price,
            on=saturday,
            paid_by={band_cal: half, band_dee: other},
            split=equal_shares(ada, bo),
        ).recorded_by(band_cal, at=noon)
    )
    yield robotics(
        parts.charge(
            price,
            on=saturday,
            paid_by={ada: half, bo: other},
            split=equal_shares(robot_cal, robot_dee),
        ).recorded_by(ada, at=noon)
    )
    yield band(
        expect(
            prints.has_shares({ada: half, bo: other}),
            group.suggests(transfer(ada, band_cal, half), bo_to_dee),
        )
    )
    yield robotics(expect(parts.has_shares({robot_cal: half, robot_dee: other})))
    yield robotics(robot_plan)
    yield band(
        ada.pays(band_cal, cents(first), on=saturday, id="start")
        .recorded_by(ada, at=noon)
        .focus_on(ada)
    )
    yield band(
        expect(
            group.has_payment_count(1),
            group.has_payment_total(cents(first), sender=ada, recipient=band_cal),
        )
    )
    yield robotics(robot_plan)


def waiting(payments: int) -> GroupedSteps:
    """Cal gives Ada her $50 back. Neither Bo nor Dee has money to go first."""
    yield band(
        expect(
            group.has_payment_count(payments),
            group.has_payment_total(half, sender=ada, recipient=band_cal),
            group.suggests(bo_to_dee),
        )
    )
    yield robotics(robot_plan)
    yield robotics(last)
    yield robotics(
        expect(
            group.has_payment_count(1),
            group.has_payment_total(half, sender=robot_cal, recipient=ada),
            group.suggests(dee_to_bo),
        )
    )
    yield band(expect(bo.owes(other), band_dee.can_collect(other), group.suggests(bo_to_dee)))


@scenario(id="clubs.two_cents", start=clubs)
def case_two_cents() -> GroupedSteps:
    """Ada sends Cal two cents and then the suggested $49.98. Bo and Dee have to wait."""
    yield from opening(2)
    yield band(expect(group.suggests(transfer(ada, band_cal, cents(4998)), bo_to_dee)))
    yield band(ada.pays(band_cal, cents(4998), on=saturday, id="rest").recorded_by(ada, at=noon))
    yield from waiting(2)


@scenario(id="clubs.one_cent", start=clubs)
def case_one_cent() -> GroupedSteps:
    """A penny to Cal lets four full suggestions in turn settle both clubs."""
    yield from opening(1)
    bo_to_cal = transfer(bo, band_cal, other)
    yield band(expect(group.suggests(transfer(ada, band_dee, other), bo_to_cal)))
    yield band(ada.pays(band_dee, other, on=saturday, id="rest").recorded_by(ada, at=noon))
    yield band(expect(group.suggests(bo_to_cal)))
    yield robotics(robot_plan)
    yield robotics(robot_dee.pays(bo, other, on=saturday, id="dee").recorded_by(robot_dee, at=noon))
    yield robotics(expect(group.suggests(cal_to_ada)))
    yield band(expect(group.suggests(bo_to_cal)))
    yield band(bo.pays(band_cal, other, on=saturday, id="bo").recorded_by(bo, at=noon))
    yield band(
        expect(
            group.has_payment_count(3),
            group.has_payment_total(price),
            group.has_payment_total(other, sender=ada, recipient=band_dee),
            group.has_payment_total(other, sender=bo, recipient=band_cal),
            group.everyone_is_settled(),
            group.suggests(),
        )
    )
    yield robotics(expect(group.suggests(cal_to_ada)))
    yield robotics(last)
    yield robotics(
        expect(
            group.has_payment_count(2),
            group.has_payment_total(price),
            group.has_payment_total(other, sender=robot_dee, recipient=bo),
            group.has_payment_total(half, sender=robot_cal, recipient=ada),
            group.everyone_is_settled(),
            group.suggests(),
        )
    )


@scenario(id="clubs.full", start=clubs)
def case_full() -> GroupedSteps:
    """Paying Cal the full $50 immediately leaves the same two friends waiting."""
    yield from opening(5000)
    yield from waiting(1)


@scenario(id="clubs.cal_chooses_bo", start=clubs)
def case_cal_chooses_bo() -> GroupedSteps:
    """Cal uses Ada's full payment to pay Bo first, although Robotics suggests Ada."""
    yield from opening(5000)
    yield band(expect(group.suggests(bo_to_dee), group.has_payment_total(half)))
    yield robotics(robot_plan)
    yield robotics(
        robot_cal.pays(bo, other, on=saturday, id="bo-first").recorded_by(robot_cal, at=noon)
    )
    penny = transfer(robot_cal, ada, cents(1))
    yield robotics(expect(group.suggests(penny, transfer(robot_dee, ada, other))))
    yield band(expect(group.suggests(bo_to_dee)))
    yield band(bo.pays(band_dee, other, on=saturday, id="bo").recorded_by(bo, at=noon))
    yield band(
        expect(
            group.everyone_is_settled(),
            group.suggests(),
            group.has_payment_count(2),
            group.has_payment_total(price),
            group.has_payment_total(other, sender=bo, recipient=band_dee),
        )
    )
    yield robotics(
        robot_dee.pays(ada, other, on=saturday, id="dee").recorded_by(robot_dee, at=noon)
    )
    yield robotics(expect(group.suggests(penny)))
    yield robotics(
        robot_cal.pays(ada, cents(1), on=saturday, id="rest").recorded_by(robot_cal, at=noon)
    )
    yield robotics(
        expect(
            group.everyone_is_settled(),
            group.suggests(),
            group.has_payment_count(3),
            group.has_payment_total(price),
            group.has_payment_total(other, sender=robot_cal, recipient=bo),
            group.has_payment_total(other, sender=robot_dee, recipient=ada),
            group.has_payment_total(cents(1), sender=robot_cal, recipient=ada),
        )
    )
