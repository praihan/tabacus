"""Ana can keep a shortest plan by paying Cy $10 or $30. Paying $20 adds a transfer."""

from casebook import (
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
from casebook.declaration.vocabulary import RecordedAction, Transfer

ana, bo, cy, dev = (member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
market = circle("Produce boxes", members=(ana, bo, cy, dev))
saturday = day("2026-12-12")


def boxes() -> Steps:
    receipt = expense("two-boxes")
    yield receipt.charge(
        dollars(80),
        on=saturday,
        paid_by={cy: dollars(30), dev: dollars(50)},
        split=equal_shares(ana, bo),
    ).recorded_by(cy, at=instant("2026-12-12 10:00Z"))
    yield expect(
        receipt.has_shares({ana: dollars(40), bo: dollars(40)}),
        group.suggests(
            transfer(ana, cy, dollars(30)),
            transfer(ana, dev, dollars(10)),
            transfer(bo, dev, dollars(40)),
        ),
    )
    yield bo.pays(dev, dollars(20), on=saturday, id="bo-installment").recorded_by(
        bo, at=instant("2026-12-12 11:00Z")
    )
    yield expect(
        payment("bo-installment").has_amount(dollars(20)),
        ana.owes(dollars(40)),
        group.suggests(
            transfer(ana, cy, dollars(10)),
            transfer(ana, dev, dollars(30)),
            transfer(bo, cy, dollars(20)),
        ),
    )


def ana_sends(amount: int) -> RecordedAction:
    return ana.pays(cy, dollars(amount), on=saturday, id="ana-to-cy").recorded_by(
        ana, at=instant("2026-12-12 12:00Z")
    )


def finish(plan: tuple[Transfer, ...]) -> Steps:
    for i, leg in enumerate(plan):
        yield expect(group.suggests(*plan[i:]))
        yield leg.sender.pays(leg.recipient, leg.amount, on=saturday, id=f"rest-{i}").recorded_by(
            leg.sender, at=instant(f"2026-12-12 13:0{i}Z")
        )
    yield expect(group.everyone_is_settled())


@scenario(id="produce.ana_uses_refreshed_ten", start=market)
def case_ten() -> Steps:
    """Ana sends Cy $10 and finishes her box with one $30 transfer to Dev."""
    yield from boxes()
    yield ana_sends(10).focus_on(ana)
    yield from finish((transfer(ana, dev, dollars(30)), transfer(bo, cy, dollars(20))))
    yield expect(
        group.has_payment_count(3, after=payment("bo-installment")),
        group.has_payment_count(2, sender=ana),
    )


@scenario(id="produce.ana_keeps_original_thirty", start=market)
def case_thirty() -> Steps:
    """Ana's original $30 to Cy leaves two more payments, both to Dev."""
    yield from boxes()
    yield ana_sends(30)
    yield from finish((transfer(ana, dev, dollars(10)), transfer(bo, dev, dollars(20))))
    yield expect(
        group.has_payment_count(3, after=payment("bo-installment")),
        group.has_payment_count(2, sender=ana),
    )


@scenario(id="produce.ana_sends_twenty", start=market)
def case_twenty() -> Steps:
    """Paying Cy $20 leaves Ana needing two more transfers to settle her $40 box."""
    yield from boxes()
    yield ana_sends(20).focus_on(ana)
    yield from finish(
        (
            transfer(ana, cy, dollars(10)),
            transfer(ana, dev, dollars(10)),
            transfer(bo, dev, dollars(20)),
        )
    )
    yield expect(
        group.has_payment_count(4, after=payment("bo-installment")),
        group.has_payment_count(3, sender=ana),
    )
