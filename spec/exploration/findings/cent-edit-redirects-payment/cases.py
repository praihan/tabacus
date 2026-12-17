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


def _through_correction() -> Steps:
    """Dev's correction swaps the two suggested recipients."""
    yield booking.charge(
        dollars(400),
        on=saturday,
        paid_by={cy: dollars(200), dev: dollars(200)},
        split=equal_shares(ana, bo, cy, dev),
    ).recorded_by(cy, at=instant("2026-10-10 18:00Z"))
    yield expect(group.suggests(transfer(ana, cy, dollars(100)), transfer(bo, dev, dollars(100))))

    yield booking.correct_charge(
        cents(40_001), paid_by={cy: dollars(200), dev: cents(20_001)}
    ).recorded_by(dev, at=instant("2026-10-10 18:01Z"))
    yield expect(group.suggests(transfer(ana, dev, cents(10_001)), transfer(bo, cy, dollars(100))))


def _through_anas_payment() -> Steps:
    """Ana follows the first plan and records her payment after Dev's correction."""
    yield from _through_correction()
    # The ledger records only the day of payment and the instant of entry.
    yield ana.pays(cy, dollars(100), on=saturday, id="ana-paid").recorded_by(
        ana, at=instant("2026-10-10 18:05Z")
    )
    yield expect(group.suggests(transfer(ana, dev, cents(1)), transfer(bo, dev, dollars(100))))


@scenario(id="settlement.cabin.mixed_suggestions", start=friends)
def case_mixed_suggestions() -> Steps:
    """Ana and Bo follow different versions of the plan, leaving Cy to forward $100."""
    # In this story both transfers happen outside Tabacus before either is recorded.
    yield from _through_anas_payment()
    yield (
        bo.pays(cy, dollars(100), on=saturday, id="bo-paid")
        .recorded_by(bo, at=instant("2026-10-10 18:06Z"))
        .focus_on(cy, note="Both senders paid Cy. Cy now has $100 of Dev’s reimbursement.")
    )
    yield expect(
        group.has_balances({ana: cents(-1), bo: cents(0), cy: dollars(-100), dev: cents(10_001)}),
        group.suggests(transfer(ana, dev, cents(1)), transfer(cy, dev, dollars(100))),
    )


@scenario(id="settlement.cabin.original_suggestions", start=friends)
def case_original_suggestions() -> Steps:
    """Ana and Bo both follow the original plan, leaving only a cent to settle."""
    yield from _through_anas_payment()
    # Bo would also pay Dev if he checked again after Ana's entry.
    yield (
        bo.pays(dev, dollars(100), on=saturday, id="bo-paid")
        .recorded_by(bo, at=instant("2026-10-10 18:06Z"))
        .focus_on(cy, note="Keeping the original recipients leaves only the extra cent unpaid.")
    )
    yield expect(group.suggests(transfer(ana, dev, cents(1))), cy.is_settled(), ana.owes(cents(1)))


def _through_bos_payment() -> Steps:
    """Bo records his payment first. Ana's current suggestion is entirely to Dev."""
    yield from _through_correction()
    yield bo.pays(cy, dollars(100), on=saturday, id="bo-paid").recorded_by(
        bo, at=instant("2026-10-10 18:05Z")
    )
    yield expect(group.suggests(transfer(ana, dev, cents(10_001))))


@scenario(id="settlement.cabin.ana_uses_original_after_bo", start=friends)
def case_ana_uses_original_after_bo() -> Steps:
    """Recording Bo first still leaves Cy forwarding $100 if Ana uses her original plan."""
    yield from _through_bos_payment()
    yield ana.pays(cy, dollars(100), on=saturday, id="ana-paid").recorded_by(
        ana, at=instant("2026-10-10 18:06Z")
    )
    yield expect(group.suggests(transfer(ana, dev, cents(1)), transfer(cy, dev, dollars(100))))


@scenario(id="settlement.cabin.ana_rechecks_after_bo", start=friends)
def case_ana_rechecks_after_bo() -> Steps:
    """After Bo records his payment, Ana follows the current suggestion and everyone settles."""
    yield from _through_bos_payment()
    yield ana.pays(dev, cents(10_001), on=saturday, id="ana-paid").recorded_by(
        ana, at=instant("2026-10-10 18:06Z")
    )
    yield expect(group.everyone_is_settled())
