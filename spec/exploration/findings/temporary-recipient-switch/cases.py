"""With two bank installments, a third member's recipient can change only in the middle."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    step,
    transfer,
)
from casebook.declaration.vocabulary import Member, RecordedAction, Transfer

ana, bo, cy, dev, eli = (
    member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli"), 1)
)
club = circle("Book order", members=(ana, bo, cy, dev, eli))
friday, saturday = day("2026-12-11"), day("2026-12-12")
initial = (
    transfer(ana, dev, dollars(10)),
    transfer(ana, eli, dollars(40)),
    transfer(bo, dev, dollars(20)),
    transfer(cy, dev, dollars(10)),
)
just_ana = (
    transfer(ana, dev, dollars(40)),
    transfer(bo, eli, dollars(20)),
    transfer(cy, eli, dollars(10)),
)
just_bo = (
    transfer(ana, dev, dollars(10)),
    transfer(ana, eli, dollars(40)),
    transfer(bo, dev, dollars(10)),
    transfer(cy, dev, dollars(10)),
)
both = (
    transfer(ana, dev, dollars(10)),
    transfer(ana, eli, dollars(30)),
    transfer(bo, dev, dollars(10)),
    transfer(cy, dev, dollars(10)),
)


@step
def order() -> Steps:
    books = expense("books")
    yield books.charge(
        dollars(80),
        on=friday,
        paid_by={dev: dollars(40), eli: dollars(40)},
        split={ana: 5, bo: 2, cy: 1},
    ).recorded_by(dev, at=instant("2026-12-11 09:00Z"))
    yield expect(
        books.has_shares({ana: dollars(50), bo: dollars(20), cy: dollars(10)}),
        group.suggests(*initial),
    )


def ten(sender: Member, recipient: Member, key: str, h: int) -> RecordedAction:
    return sender.pays(recipient, dollars(10), on=saturday, id=key).recorded_by(
        sender, at=instant(f"2026-12-12 {h:02}:00Z")
    )


def settle(plan: tuple[Transfer, ...]) -> Steps:
    for i, t in enumerate(plan):
        yield expect(group.suggests(*plan[i:]))
        yield t.sender.pays(t.recipient, t.amount, on=saturday, id=f"balance-{i}").recorded_by(
            t.sender, at=instant(f"2026-12-12 16:0{i}Z")
        )
    yield expect(group.everyone_is_settled())


@scenario(id="books.ana_bank_first_changes_cys_recipient_twice", start=club)
def case_ana_bank_first() -> Steps:
    """Cy is directed to Dev, then Eli, then Dev again without making a payment."""
    yield order()
    yield ten(ana, eli, "ana-bank", 10).focus_on(
        cy, note="Ana’s confirmation temporarily redirects Cy’s payment to Eli."
    )
    yield expect(
        cy.owes(dollars(10)),
        group.suggests(*just_ana),
    )
    yield ten(bo, dev, "bo-bank", 11)
    yield expect(cy.owes(dollars(10)), group.suggests(*both), group.has_payment_count(0, sender=cy))


@scenario(id="books.bo_bank_first_preserves_cys_recipient", start=club)
def case_bo_bank_first() -> Steps:
    """The same two confirmations in reverse order keep Cy paying Dev throughout."""
    yield order()
    yield ten(bo, dev, "bo-bank", 10).focus_on(
        cy, note="Recording Bo’s payment first leaves Cy paying Dev."
    )
    yield expect(group.suggests(*just_bo))
    yield ten(ana, eli, "ana-bank", 11)
    yield expect(group.suggests(*both), group.has_payment_count(0, sender=cy))


@scenario(id="books.cy_pays_before_only_ana_clears", start=club)
def case_cy_commits() -> Steps:
    """Cy's early $10 to Dev leaves three further payments after Ana's installment."""
    yield order()
    yield ten(cy, dev, "cy", 9)
    yield ten(ana, eli, "ana-bank", 10)
    yield expect(payment("cy").has_amount(dollars(10)))
    yield from settle(
        (
            transfer(ana, dev, dollars(10)),
            transfer(ana, eli, dollars(30)),
            transfer(bo, dev, dollars(20)),
        )
    )
    yield expect(group.has_payment_count(3, after=payment("ana-bank")))


@scenario(id="books.cy_waits_for_only_ana", start=club)
def case_cy_waits() -> Steps:
    """With Bo's installment canceled, three payments settle everyone after Ana's bank clears."""
    yield order()
    yield ten(ana, eli, "ana-bank", 10)
    yield from settle(just_ana)
    yield expect(group.has_payment_count(3, after=payment("ana-bank")))


# Team order with three banks. The four kits and the three card totals both sum to $230.
fay, gia = member("Fay", id=6), member("Gia", id=7)
team = circle("Team kit", members=(ana, bo, cy, dev, eli, fay, gia))
just_eli_and_gia = (
    transfer(ana, dev, dollars(50)),
    transfer(bo, fay, dollars(60)),
    transfer(eli, cy, dollars(40)),
    transfer(gia, cy, dollars(40)),
)


@step
def kits() -> Steps:
    kit = expense("team-order")
    yield kit.charge(
        dollars(230),
        on=friday,
        paid_by={cy: dollars(80), dev: dollars(70), fay: dollars(80)},
        split={ana: 5, bo: 6, eli: 6, gia: 6},
    ).recorded_by(cy, at=instant("2026-12-11 10:00Z"))
    yield expect(
        kit.has_shares({ana: dollars(50), bo: dollars(60), eli: dollars(60), gia: dollars(60)}),
        group.suggests(
            transfer(ana, cy, dollars(20)),
            transfer(ana, dev, dollars(10)),
            transfer(ana, fay, dollars(20)),
            transfer(bo, cy, dollars(60)),
            transfer(eli, dev, dollars(60)),
            transfer(gia, fay, dollars(60)),
        ),
    )


def eli_and_gia_pay() -> Steps:
    yield eli.pays(dev, dollars(20), on=saturday, id="eli-bank").recorded_by(
        eli, at=instant("2026-12-12 11:00Z")
    )
    yield gia.pays(fay, dollars(20), on=saturday, id="gia-bank").recorded_by(
        gia, at=instant("2026-12-12 12:00Z")
    )


@scenario(id="kits.two_banks_ana_waits", start=team)
def case_two_banks_ana_waits() -> Steps:
    """With two confirmed installments, Ana can settle her whole kit with Dev."""
    yield kits()
    yield from eli_and_gia_pay()
    yield expect(ana.owes(dollars(50)))
    yield from settle(just_eli_and_gia)
    yield expect(group.has_payment_count(1, sender=ana))


@scenario(id="kits.two_banks_ana_sends_twenty", start=team)
def case_two_banks_ana_sends_twenty() -> Steps:
    """Ana sends $20 early and now needs two more payments for her own kit."""
    yield kits()
    yield ana.pays(fay, dollars(20), on=saturday, id="ana-fay").recorded_by(
        ana, at=instant("2026-12-12 09:00Z")
    )
    yield from eli_and_gia_pay()
    yield expect(
        payment("ana-fay").has_amount(dollars(20)),
        ana.owes(dollars(30)),
    )
    yield from settle(
        (
            transfer(ana, cy, dollars(20)),
            transfer(ana, dev, dollars(10)),
            transfer(bo, cy, dollars(60)),
            transfer(eli, dev, dollars(40)),
            transfer(gia, fay, dollars(40)),
        )
    )
    yield expect(group.has_payment_count(2, sender=ana, after=payment("ana-fay")))


@scenario(id="kits.all_three_banks_ana_pays_fay_again", start=team)
def case_ana_pays_fay_again() -> Steps:
    """Bo's $10 confirmation restores Ana's $20 instruction without changing her $50 balance."""
    yield kits()
    yield from eli_and_gia_pay()
    yield expect(group.suggests(*just_eli_and_gia))
    yield ten(bo, cy, "bo-bank", 13)
    yield expect(ana.owes(dollars(50)))
    yield from settle(
        (
            transfer(ana, cy, dollars(30)),
            transfer(ana, fay, dollars(20)),
            transfer(bo, dev, dollars(50)),
            transfer(eli, cy, dollars(40)),
            transfer(gia, fay, dollars(40)),
        )
    )
