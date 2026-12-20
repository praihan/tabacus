"""A hypothetical $500 transfer limit belongs to the service the coaches use."""

from casebook import (
    Member,
    RecordedAction,
    Steps,
    Transfer,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    transfer,
)

ana, bo, cy, dev = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3), member("Dev", id=4)
eli, flo, gus, hal = (
    member("Eli", id=5),
    member("Flo", id=6),
    member("Gus", id=7),
    member("Hal", id=8),
)
club = circle("League", members=(ana, bo, cy, dev, eli, flo, gus, hal))
today = day("2026-11-07")
order = expense("jerseys")
cards = {eli: dollars(700), flo: dollars(800), gus: dollars(250), hal: dollars(400)}
costs = {ana: dollars(700), bo: dollars(800), cy: dollars(300), dev: dollars(350)}
small = (
    transfer(cy, gus, dollars(250)),
    transfer(cy, hal, dollars(50)),
    transfer(dev, hal, dollars(350)),
)
second = transfer(bo, flo, dollars(800))


def uniforms() -> Steps:
    yield order.charge(
        dollars(2150), on=today, paid_by=cards, split={ana: 14, bo: 16, cy: 6, dev: 7}
    ).recorded_by(eli, at=instant("2026-11-07 16:00Z"))
    yield expect(
        order.has_contributions(cards),
        order.has_shares(costs),
        group.suggests(transfer(ana, eli, dollars(700)), second, *small),
    )


def send(row: Transfer, minute: int) -> RecordedAction:
    """Record one transfer the service can accept."""
    assert 0 < row.amount.cents <= 50000
    return row.sender.pays(row.recipient, row.amount, on=today, id=f"send-{minute}").recorded_by(
        row.sender, at=instant(f"2026-11-07 17:{minute:02d}Z")
    )


def finish(*remaining: Transfer) -> Steps:
    for i, row in enumerate(remaining):
        yield expect(group.suggests(*remaining[i:]))
        yield send(row, 10 + i)
    yield expect(
        group.has_payment_total(dollars(2150)),
        *(group.has_payment_total(x, sender=m) for m, x in costs.items()),
        *(group.has_payment_total(x, recipient=m) for m, x in cards.items()),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="league.split", start=club)
def case_split() -> Steps:
    """Ana pays Eli $500 of $700 and Bo splits his $800 too. Settlement takes seven transfers."""
    yield from uniforms()
    yield send(transfer(ana, eli, dollars(500)), 1).focus_on(ana)
    balance = transfer(ana, eli, dollars(200))
    yield expect(group.suggests(balance, second, *small))
    yield send(balance, 2)
    yield expect(group.suggests(second, *small))
    yield send(transfer(bo, flo, dollars(500)), 3)
    yield from finish(transfer(bo, flo, dollars(300)), *small)
    yield expect(
        group.has_payment_count(7),
        group.has_payment_count(2, sender=ana, recipient=eli),
        group.has_payment_count(2, sender=bo, recipient=flo),
    )


@scenario(id="league.switch", start=club)
def case_switch() -> Steps:
    """Ana starts with $450 to Flo. Five new suggestions finish the order within the limit."""
    yield from uniforms()
    yield send(transfer(ana, flo, dollars(450)), 1).focus_on(ana)
    yield from finish(
        transfer(ana, gus, dollars(250)),
        transfer(bo, eli, dollars(400)),
        transfer(bo, hal, dollars(400)),
        transfer(cy, eli, dollars(300)),
        transfer(dev, flo, dollars(350)),
    )
    yield expect(
        group.has_payment_count(6), group.has_payment_total(dollars(450), sender=ana, recipient=flo)
    )


bulk = expense("second-order")
bulk_cards = {eli: dollars(2600), flo: dollars(700), gus: dollars(700), hal: dollars(700)}
bulk_costs = {ana: dollars(2100), bo: dollars(800), cy: dollars(800), dev: dollars(1000)}


def first_installment(amount: int) -> Steps:
    """Another order in the same league. All six instructions exceed the limit."""
    yield bulk.charge(
        dollars(4700), on=today, paid_by=bulk_cards, split={ana: 42, bo: 16, cy: 16, dev: 20}
    ).recorded_by(eli, at=instant("2026-11-07 16:00Z"))
    yield expect(
        bulk.has_contributions(bulk_cards),
        bulk.has_shares(bulk_costs),
        group.suggests(
            transfer(ana, flo, dollars(700)),
            transfer(ana, gus, dollars(700)),
            transfer(ana, hal, dollars(700)),
            transfer(bo, eli, dollars(800)),
            transfer(cy, eli, dollars(800)),
            transfer(dev, eli, dollars(1000)),
        ),
    )
    yield send(transfer(ana, flo, dollars(amount)), 1).focus_on(ana)


def installments(*lines: tuple[Member, Member, tuple[int, ...]]) -> Steps:
    """Each tuple gives the successive amounts on the first line, in dollars.

    All later lines should stay unchanged. Pay at most $500 at each step.
    """
    minute = 2
    for i, (sender, recipient, amounts) in enumerate(lines):
        later = tuple(transfer(s, r, dollars(due[0])) for s, r, due in lines[i + 1 :])
        for value in amounts:
            yield expect(group.suggests(transfer(sender, recipient, dollars(value)), *later))
            yield send(transfer(sender, recipient, dollars(min(value, 500))), minute)
            minute += 1
    yield expect(
        group.has_payment_total(dollars(4700)),
        *(group.has_payment_total(x, sender=m) for m, x in bulk_costs.items()),
        *(group.has_payment_total(x, recipient=m) for m, x in bulk_cards.items()),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="bulk.maximum", start=club)
def case_maximum() -> Steps:
    """Starting with $500 sends Ana to Eli next. The group needs thirteen payments."""
    yield from first_installment(500)
    yield from installments(
        (ana, eli, (1600, 1100, 600, 100)),
        (bo, flo, (100,)),
        (bo, gus, (700, 200)),
        (cy, flo, (100,)),
        (cy, hal, (700, 200)),
        (dev, eli, (1000, 500)),
    )
    yield expect(
        group.has_payment_count(13),
        group.has_payment_total(dollars(500), sender=ana, recipient=flo),
        group.has_payment_total(dollars(1600), sender=ana, recipient=eli),
    )


@scenario(id="bulk.smaller_first", start=club)
def case_smaller_first() -> Steps:
    """Starting with $200 keeps Ana paying Flo. The group needs twelve payments."""
    yield from first_installment(200)
    yield from installments(
        (ana, flo, (500,)),
        (ana, gus, (700, 200)),
        (ana, hal, (700, 200)),
        (bo, eli, (800, 300)),
        (cy, eli, (800, 300)),
        (dev, eli, (1000, 500)),
    )
    yield expect(
        group.has_payment_count(12),
        group.has_payment_total(dollars(700), sender=ana, recipient=flo),
        group.has_payment_count(0, sender=ana, recipient=eli),
    )
