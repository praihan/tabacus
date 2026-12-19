"""Three transfers all recorded together after a weekend event."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Home", members=(maya, jo))
saturday = day("2026-12-12")
batch = instant("2026-12-12 18:00Z")


def refund(prefix: str) -> Steps:
    """Jo adds an unnecessary $100. Maya returns it in full."""
    bill = maya.pays_for("tools", dollars(500), on=saturday, split={jo: 1}).recorded_by(
        maya, at=batch
    )
    first = jo.pays(maya, dollars(500), on=saturday, id=prefix + "3").recorded_by(jo, at=batch)
    extra = jo.pays(maya, dollars(100), on=saturday, id=prefix + "2").recorded_by(jo, at=batch)
    returned = maya.pays(jo, dollars(100), on=saturday, id=prefix + "1").recorded_by(jo, at=batch)
    yield bill
    yield first
    yield expect(group.everyone_is_settled(), group.suggests())
    yield extra
    yield expect(
        maya.owes(dollars(100)),
        jo.can_collect(dollars(100)),
        group.suggests(transfer(maya, jo, dollars(100))),
    )
    yield returned.focus_on(jo)
    middle = payment(prefix + "2")
    yield expect(
        group.has_history(bill, first, extra, returned),
        group.has_payment_total(dollars(700)),
        group.has_payment_count(3),
        group.has_payment_count(1, after=middle),
        group.has_payment_total(dollars(100), sender=maya, recipient=jo, after=middle),
        group.has_payment_count(0, sender=jo, after=middle),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="tools.numbers", start=home)
def case_numbers() -> Steps:
    """The payment IDs in entry order are 3, 2 and 1."""
    yield from refund("")


@scenario(id="tools.labels", start=home)
def case_labels() -> Steps:
    """Adding a letter to each payment ID keeps the same money and history order."""
    yield from refund("p")
