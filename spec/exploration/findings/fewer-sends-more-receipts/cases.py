"""Two sends per diner can require three incoming transfers for the same shopper."""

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
    scenario,
    step,
    transfer,
)
from casebook.declaration.vocabulary import RecordedAction, Transfer

ana, bo, cy, dev, eli, fay, gia = (
    member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Fay", "Gia"), 1)
)
market = circle("Market picnic", members=(ana, bo, cy, dev, eli, fay, gia))
saturday = day("2026-12-12")
usual = (
    transfer(ana, dev, dollars(10)),
    transfer(ana, eli, dollars(20)),
    transfer(ana, fay, dollars(20)),
    transfer(bo, dev, dollars(10)),
    transfer(bo, gia, dollars(40)),
    transfer(cy, gia, dollars(50)),
)
two_sends = (
    transfer(ana, dev, dollars(20)),
    transfer(ana, gia, dollars(30)),
    transfer(bo, eli, dollars(20)),
    transfer(bo, gia, dollars(30)),
    transfer(cy, fay, dollars(20)),
    transfer(cy, gia, dollars(30)),
)


@step
def picnic(extra_at_first_stall: int = 0) -> Steps:
    bill = expense("picnic-boxes")
    contributions = {
        dev: dollars(20 + extra_at_first_stall),
        eli: dollars(20),
        fay: dollars(20),
        gia: dollars(90 - extra_at_first_stall),
    }
    yield bill.charge(
        dollars(150), on=saturday, paid_by=contributions, split=equal_shares(ana, bo, cy)
    ).recorded_by(dev, at=instant("2026-12-12 11:00Z"))
    yield expect(
        bill.has_contributions(contributions),
        bill.has_shares({diner: dollars(50) for diner in (ana, bo, cy)}),
    )


def send(index: int, leg: Transfer) -> RecordedAction:
    return leg.sender.pays(leg.recipient, leg.amount, on=saturday, id=f"bank-{index}").recorded_by(
        leg.sender, at=instant(f"2026-12-12 13:0{index}Z")
    )


def all_but_last(plan: tuple[Transfer, ...], *, check_suggestions: bool) -> Steps:
    for index, leg in enumerate(plan[:-1]):
        if check_suggestions:
            yield expect(group.suggests(*plan[index:]))
        yield send(index, leg)
    if check_suggestions:
        yield expect(group.suggests(plan[-1]))


@step
def last_payment(plan: tuple[Transfer, ...]) -> Steps:
    yield send(len(plan) - 1, plan[-1])
    yield expect(group.everyone_is_settled())


def settle(plan: tuple[Transfer, ...], *, check_suggestions: bool) -> Steps:
    yield from all_but_last(plan, check_suggestions=check_suggestions)
    yield last_payment(plan)


@scenario(id="picnic.busiest_diner_sends_three", start=market)
def case_current_suggestions() -> Steps:
    """Ana pays three shoppers. Gia receives two transfers for her $90."""
    yield picnic()
    yield from all_but_last(usual, check_suggestions=True)
    yield last_payment(usual).focus_on(gia)
    yield expect(
        group.has_payment_count(2, recipient=gia),
        group.has_payment_total(dollars(90), recipient=gia),
        group.has_payment_count(3, sender=ana),
        group.has_payment_count(6),
    )


@scenario(id="picnic.two_each_means_gia_receives_three", start=market)
def case_two_each() -> Steps:
    """All three diners send twice and Gia reconciles three $30 transfers."""
    yield picnic()
    yield expect(group.suggests(*usual))
    yield from all_but_last(two_sends, check_suggestions=False)
    yield last_payment(two_sends).focus_on(gia)
    yield expect(
        group.has_payment_count(3, recipient=gia),
        group.has_payment_total(dollars(90), recipient=gia),
        group.has_payment_count(6),
    )
    for diner in (ana, bo, cy):
        yield expect(
            group.has_payment_count(2, sender=diner),
            group.has_payment_total(dollars(30), sender=diner, recipient=gia),
        )


@scenario(id="picnic.one_stall_ten_more", start=market)
def case_different_advances() -> Steps:
    """A $10 change in who paid the stalls lets everyone finish with at most two transfers."""
    yield picnic(extra_at_first_stall=10)
    yield from settle(
        (
            transfer(ana, dev, dollars(30)),
            transfer(ana, eli, dollars(20)),
            transfer(bo, fay, dollars(20)),
            transfer(bo, gia, dollars(30)),
            transfer(cy, gia, dollars(50)),
        ),
        check_suggestions=True,
    )
    yield expect(
        group.has_payment_count(5),
        group.has_payment_count(2, sender=ana),
        group.has_payment_count(2, sender=bo),
        group.has_payment_count(1, sender=cy),
    )


@step
def smaller_boxes() -> Steps:
    meal = expense("three-smaller-boxes")
    yield meal.charge(
        dollars(90),
        on=saturday,
        split=equal_shares(ana, bo, cy),
        paid_by={dev: dollars(10), eli: dollars(10), fay: dollars(10), gia: dollars(60)},
    ).recorded_by(dev, at=instant("2026-12-12 11:00Z"))
    yield expect(meal.has_shares({diner: dollars(30) for diner in (ana, bo, cy)}))


@scenario(id="picnic.smaller_boxes_five_payments", start=market)
def case_smaller_boxes_five() -> Steps:
    """Five payments settle the group, with Ana paying three separate shoppers."""
    yield smaller_boxes()
    yield from settle(
        (
            transfer(ana, dev, dollars(10)),
            transfer(ana, eli, dollars(10)),
            transfer(ana, fay, dollars(10)),
            transfer(bo, gia, dollars(30)),
            transfer(cy, gia, dollars(30)),
        ),
        check_suggestions=True,
    )
    yield expect(
        group.has_payment_count(5),
        group.has_payment_count(3, sender=ana),
        group.has_payment_count(2, recipient=gia),
    )


@scenario(id="picnic.smaller_boxes_two_per_diner", start=market)
def case_smaller_boxes_two_each() -> Steps:
    """All three diners can use two payments each if the group accepts a sixth transfer."""
    yield smaller_boxes()
    yield from settle(
        (
            transfer(ana, dev, dollars(10)),
            transfer(ana, gia, dollars(20)),
            transfer(bo, eli, dollars(10)),
            transfer(bo, gia, dollars(20)),
            transfer(cy, fay, dollars(10)),
            transfer(cy, gia, dollars(20)),
        ),
        check_suggestions=False,
    )
    yield expect(
        group.has_payment_count(6),
        group.has_payment_count(2, sender=ana),
        group.has_payment_count(2, sender=bo),
        group.has_payment_count(2, sender=cy),
        group.has_payment_count(3, recipient=gia),
    )


hal, ida = member("Hal", id=8), member("Ida", id=9)
family_picnic = circle(
    "Picnic with a family box", members=(ana, bo, cy, dev, eli, fay, gia, hal, ida)
)
seven = (*usual, transfer(hal, ida, dollars(70)))


def add_family_box() -> Steps:
    yield picnic()
    yield ida.pays_for("family-box", dollars(70), on=saturday, split=equal_shares(hal)).recorded_by(
        ida, at=instant("2026-12-12 11:15Z")
    )
    yield expect(group.suggests(*seven))


@scenario(id="picnic.direct_family_reimbursement", start=family_picnic)
def case_seven_payments() -> Steps:
    """Hal reimburses Ida directly and the nine friends settle in seven payments."""
    yield from add_family_box()
    yield from settle(seven, check_suggestions=True)
    yield expect(group.has_payment_count(7), group.has_payment_count(1, sender=hal, recipient=ida))


@scenario(id="picnic.extra_payment_caps_both_workloads", start=family_picnic)
def case_eight_payments() -> Steps:
    """Eight payments let all nine friends send or receive at most twice."""
    yield from add_family_box()
    yield from settle(
        (
            transfer(ana, fay, dollars(10)),
            transfer(ana, ida, dollars(40)),
            transfer(bo, fay, dollars(10)),
            transfer(bo, gia, dollars(40)),
            transfer(cy, eli, dollars(20)),
            transfer(cy, ida, dollars(30)),
            transfer(hal, dev, dollars(20)),
            transfer(hal, gia, dollars(50)),
        ),
        check_suggestions=False,
    )
    yield expect(
        group.has_payment_count(8),
        *(group.has_payment_count(2, sender=person) for person in (ana, bo, cy, hal)),
        *(group.has_payment_count(2, recipient=person) for person in (fay, gia, ida)),
        group.has_payment_count(1, recipient=dev),
        group.has_payment_count(1, recipient=eli),
    )


@scenario(id="picnic.refresh_after_agreed_fay_payment", start=family_picnic)
def case_refresh_after_first_agreed_payment() -> Steps:
    """Ana pays her agreed $10 to Fay. Following the refresh gives Ana three sends in total."""
    yield from add_family_box()
    yield ana.pays(fay, dollars(10), on=saturday, id="agreed-first").recorded_by(
        ana, at=instant("2026-12-12 12:30Z")
    )
    yield from settle(
        (
            transfer(ana, dev, dollars(20)),
            transfer(ana, eli, dollars(20)),
            transfer(bo, fay, dollars(10)),
            transfer(bo, gia, dollars(40)),
            transfer(cy, gia, dollars(50)),
            transfer(hal, ida, dollars(70)),
        ),
        check_suggestions=True,
    )
    yield expect(group.has_payment_count(3, sender=ana))
