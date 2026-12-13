"""Two friends use different versions of the cabin settlement plan."""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    transfer,
)

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
friends = circle("Friends", members=(ana, bo, cy, dev))
booking = expense("cabin")
saturday = day("2026-10-10")


def _through_anas_payment() -> Steps:
    """Ana follows the first plan and records her payment after Dev's correction."""
    yield booking.charge(
        dollars(400),
        on=saturday,
        paid_by={cy: dollars(200), dev: dollars(200)},
        split=equal_shares(ana, bo, cy, dev),
    ).recorded_by(cy, at=instant("2026-10-10 18:00Z"))
    yield expect(group).suggests(transfer(ana, cy, dollars(100)), transfer(bo, dev, dollars(100)))

    yield booking.correct_charge(
        cents(40_001), paid_by={cy: dollars(200), dev: cents(20_001)}
    ).recorded_by(dev, at=instant("2026-10-10 18:01Z"))
    yield expect(group).suggests(transfer(ana, dev, cents(10_001)), transfer(bo, cy, dollars(100)))

    # Both transfers happen outside Tabacus before either is recorded.
    # The ledger records only the day of payment and the instant of entry.
    yield ana.pays(cy, dollars(100), on=saturday, id="ana-paid").recorded_by(
        ana, at=instant("2026-10-10 18:05Z")
    )
    yield expect(group).suggests(transfer(ana, dev, cents(1)), transfer(bo, dev, dollars(100)))


@scenario(id="settlement.cabin.mixed_suggestions", start=friends)
def case_mixed_suggestions() -> Steps:
    """Ana and Bo follow different versions of the plan, leaving Cy to forward $100."""
    yield from _through_anas_payment()
    yield bo.pays(cy, dollars(100), on=saturday, id="bo-paid").recorded_by(
        bo, at=instant("2026-10-10 18:06Z")
    )
    yield expect(group).has_balances(
        {ana: cents(-1), bo: cents(0), cy: dollars(-100), dev: cents(10_001)}
    )
    yield expect(group).suggests(transfer(ana, dev, cents(1)), transfer(cy, dev, dollars(100)))


@scenario(id="settlement.cabin.original_suggestions", start=friends)
def case_original_suggestions() -> Steps:
    """Ana and Bo both follow the original plan, leaving only a cent to settle."""
    yield from _through_anas_payment()
    yield bo.pays(dev, dollars(100), on=saturday, id="bo-paid").recorded_by(
        bo, at=instant("2026-10-10 18:06Z")
    )
    yield expect(group).suggests(transfer(ana, dev, cents(1)))
