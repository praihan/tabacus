"""The same $20 opening is valid for group settlement and for the bus receipt."""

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
from casebook.declaration.vocabulary import Member, RecordedAction

ana, bo, cy, dev = (member(n, id=i) for i, n in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
outing = circle("Four receipts", members=(ana, bo, cy, dev))
saturday = day("2026-12-12")


def receipts(admission: int = 30) -> Steps:
    for minute, (ref, payer, buyer, amount) in enumerate(
        (
            ("bus", bo, ana, 20),
            ("ana-admission", cy, ana, admission),
            ("cy-admission", dev, cy, 20),
            ("meal", ana, dev, 20),
        )
    ):
        bill = expense(ref)
        yield payer.pays_for(
            bill.id, dollars(amount), on=saturday, split=equal_shares(buyer)
        ).recorded_by(payer, at=instant(f"2026-12-12 10:0{minute}Z"))
        yield expect(
            bill.has_contributions({payer: dollars(amount)}),
            bill.has_shares({buyer: dollars(amount)}),
        )
    yield expect(dev.is_settled())


def send(sender: Member, recipient: Member, amount: int, minute: int) -> RecordedAction:
    return sender.pays(recipient, dollars(amount), on=saturday, id=f"bank-{minute}").recorded_by(
        sender, at=instant(f"2026-12-12 11:{minute:02}Z")
    )


def outing_receipts() -> Steps:
    yield from receipts()
    yield expect(group.suggests(transfer(ana, bo, dollars(20)), transfer(ana, cy, dollars(10))))


@step
def bus_first() -> Steps:
    yield send(ana, bo, 20, 0)
    yield expect(group.suggests(transfer(ana, cy, dollars(10))))


@scenario(id="outing.net_two_transfers", start=outing)
def case_net_balances() -> Steps:
    """The two ordinary suggestions settle the group using only Ana's $30."""
    yield from outing_receipts()
    yield bus_first()
    yield send(ana, cy, 10, 1)
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2),
        group.has_payment_total(dollars(30)),
    )


all_cards_reimbursed = expect(
    group.has_payment_total(dollars(90)),
    group.has_payment_total(dollars(20), sender=ana, recipient=bo),
    group.has_payment_total(dollars(30), sender=ana, recipient=cy),
    group.has_payment_total(dollars(20), sender=cy, recipient=dev),
    group.has_payment_total(dollars(20), sender=dev, recipient=ana),
)


@scenario(id="outing.four_whole_receipts", start=outing)
def case_reimburse_each_receipt() -> Steps:
    """Paying Cy first lets the same money cover four intact receipt reimbursements."""
    yield from outing_receipts()
    yield send(ana, cy, 30, 0).focus_on(ana)
    yield expect(group.suggests(transfer(cy, bo, dollars(20))))
    yield send(cy, dev, 20, 1)
    yield send(dev, ana, 20, 2)
    yield send(ana, bo, 20, 3)
    yield expect(group.everyone_is_settled(), group.has_payment_count(4))
    yield all_cards_reimbursed


@scenario(id="outing.bus_first_eight_transfers", start=outing)
def case_bus_first_then_installments() -> Steps:
    """With only $10 left to circulate, the three remaining receipts need seven more sends."""
    yield from outing_receipts()
    yield bus_first().focus_on(ana)
    for start in (1, 4):
        yield send(ana, cy, 10, start)
        yield send(cy, dev, 10, start + 1)
        yield send(dev, ana, 10, start + 2)
    yield send(ana, cy, 10, 7)
    yield expect(group.everyone_is_settled(), group.has_payment_count(8))
    yield all_cards_reimbursed


@scenario(id="outing.no_money_left_for_receipts", start=outing)
def case_bus_first_leaves_zero() -> Steps:
    """A $20 admission instead of $30 leaves everybody net settled after the bus payment."""
    yield from receipts(admission=20)
    yield expect(group.suggests(transfer(ana, bo, dollars(20))))
    yield send(ana, bo, 20, 0)
    yield expect(group.everyone_is_settled())
