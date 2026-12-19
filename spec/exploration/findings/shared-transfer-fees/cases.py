"""A separate fee expense follows each reimbursement."""

from casebook import (
    Member,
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

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Home", members=(maya, jo))
today = day("2026-12-12")
noon = instant("2026-12-12 12:00Z")


def supplies() -> Steps:
    """Jo owes the whole $100 before anyone uses the payment service."""
    yield maya.pays_for("supplies", dollars(100), on=today, split={jo: 1}).recorded_by(
        maya, at=noon
    )
    yield expect(jo.owes(dollars(100)), group.suggests(transfer(jo, maya, dollars(100))))


def send(n: int, sender: Member, recipient: Member, value: int, fee: int, jo_share: int) -> Steps:
    """Record both charges on the sender's statement, in cents."""
    yield sender.pays(recipient, cents(value), on=today, id=f"payment-{n}").recorded_by(
        sender, at=noon
    )
    if n == 1 and value == 10000:
        yield expect(group.everyone_is_settled(), group.suggests())
    cost = expense(f"fee-{n}")
    entry = cost.charge(
        cents(fee), on=today, paid_by=sender, split=equal_shares(maya, jo)
    ).recorded_by(sender, at=noon)
    yield entry.focus_on(maya) if n == 2 else entry
    yield expect(
        cost.has_contributions({sender: cents(fee)}),
        cost.has_shares({maya: cents(50), jo: cents(jo_share)}),
        group.has_payment_count(n),
    )


def first(fee: int, jo_share: int) -> Steps:
    """After Jo sends the suggested amount, Maya owes 50 cents in either case."""
    yield from supplies()
    yield from send(1, jo, maya, 10000, fee, jo_share)
    yield expect(
        maya.owes(cents(50)),
        jo.can_collect(cents(50)),
        group.has_payment_total(dollars(100)),
        group.suggests(transfer(maya, jo, cents(50))),
    )


@scenario(id="fees.dollar", start=home)
def case_dollar() -> Steps:
    """Even a one-cent return creates another debt. Paying that in full restarts the cycle."""
    yield from first(100, 50)
    yield from send(2, maya, jo, 1, 100, 50)
    yield expect(
        jo.owes(cents(1)),
        maya.can_collect(cents(1)),
        group.has_payment_total(cents(10001)),
        group.suggests(transfer(jo, maya, cents(1))),
    )
    yield from send(3, jo, maya, 1, 100, 50)
    yield expect(
        maya.owes(cents(50)),
        jo.can_collect(cents(50)),
        group.has_payment_total(cents(10002)),
        group.suggests(transfer(maya, jo, cents(50))),
    )


@scenario(id="fees.one_less", start=home)
def case_one_less() -> Steps:
    """At a 99-cent fee Maya settles the same 50-cent debt by sending one cent."""
    yield from first(99, 49)
    yield from send(2, maya, jo, 1, 99, 49)
    yield expect(
        group.has_payment_total(cents(10001)), group.everyone_is_settled(), group.suggests()
    )


@scenario(id="fees.overpay", start=home)
def case_overpay() -> Steps:
    """At $1 per transfer Maya can send 51 cents and Jo can return a penny."""
    yield from first(100, 50)
    yield from send(2, maya, jo, 51, 100, 50)
    yield expect(
        jo.owes(cents(51)),
        maya.can_collect(cents(51)),
        group.has_payment_total(cents(10051)),
        group.suggests(transfer(jo, maya, cents(51))),
    )
    yield from send(3, jo, maya, 1, 100, 50)
    yield expect(
        group.has_payment_total(cents(10052)), group.everyone_is_settled(), group.suggests()
    )


@scenario(id="fees.allow_for_fee", start=home)
def case_allow_for_fee() -> Steps:
    """Jo allows for Maya’s half of the $1 fee in the first payment."""
    yield from supplies()
    yield jo.pays(maya, cents(9950), on=today, id="payment").recorded_by(jo, at=noon)
    yield expect(jo.owes(cents(50)), group.suggests(transfer(jo, maya, cents(50))))
    fee = expense("fee")
    yield (
        fee.charge(dollars(1), on=today, paid_by=jo, split=equal_shares(maya, jo))
        .recorded_by(jo, at=noon)
        .focus_on(jo)
    )
    yield expect(
        fee.has_contributions({jo: dollars(1)}),
        fee.has_shares({maya: cents(50), jo: cents(50)}),
        group.has_payment_count(1),
        group.has_payment_total(cents(9950)),
        group.everyone_is_settled(),
        group.suggests(),
    )


# The club treats service fees as shared overhead. Supplies are Jo's.
leo, bo = member("Leo", id=3), member("Bo", id=4)
three = (maya, jo, leo)
four = (*three, bo)


def service(
    n: int,
    people: tuple[Member, ...],
    sender: Member,
    recipient: Member,
    value: int,
    *,
    fee: int = 120,
) -> Steps:
    """After every arrival the sender records the fee and the club divides it equally."""
    yield sender.pays(recipient, cents(value), on=today, id=f"sent-{n}").recorded_by(
        sender, at=noon
    )
    if n == 1:
        yield expect(group.everyone_is_settled(), group.suggests())
    charge = expense(f"fee-{n}")
    entry = sender.pays_for(
        charge.id, cents(fee), on=today, split=equal_shares(*people)
    ).recorded_by(sender, at=noon)
    yield entry.focus_on(leo) if n == 1 else entry
    match fee:
        case 119:
            shares = {maya: cents(40), jo: cents(40), leo: cents(39)}
        case 121:
            shares = {maya: cents(41), jo: cents(40), leo: cents(40)}
        case _:
            shares = {p: cents(40) if people == three else cents(30) for p in people}
    yield expect(
        charge.has_contributions({sender: cents(fee)}),
        charge.has_shares(shares),
        group.has_payment_count(n),
    )


@scenario(id="fees.three", start=circle("Club", members=three))
def case_three_people() -> Steps:
    """Four more transfers and four fees return the three members to the same balances."""
    yield from supplies()
    yield from service(1, three, jo, maya, 10000)
    again = expect(
        maya.owes(cents(40)),
        jo.can_collect(cents(80)),
        leo.owes(cents(40)),
        group.suggests(transfer(maya, jo, cents(40)), transfer(leo, jo, cents(40))),
    )
    yield again
    yield from service(2, three, maya, jo, 40)
    yield expect(group.suggests(transfer(leo, maya, cents(80))))
    yield from service(3, three, leo, maya, 80)
    yield expect(group.suggests(transfer(maya, leo, cents(40)), transfer(jo, leo, cents(40))))
    yield from service(4, three, maya, leo, 40)
    yield expect(group.suggests(transfer(jo, maya, cents(80))))
    yield from service(5, three, jo, maya, 80)
    yield again
    yield expect(group.has_payment_total(cents(10240)))


@scenario(id="fees.four", start=circle("Club", members=four))
def case_four_people() -> Steps:
    """Four members settle through the same service. Everyone sends part or all of a suggestion."""
    yield from supplies()
    yield from service(1, four, jo, maya, 10000)
    yield expect(
        group.suggests(
            transfer(maya, jo, cents(30)),
            transfer(leo, jo, cents(30)),
            transfer(bo, jo, cents(30)),
        )
    )
    yield from service(2, four, maya, jo, 10)
    yield expect(
        group.suggests(
            transfer(leo, maya, cents(10)),
            transfer(leo, jo, cents(50)),
            transfer(bo, maya, cents(60)),
        )
    )
    yield from service(3, four, bo, maya, 60)
    yield expect(group.suggests(transfer(maya, jo, cents(20)), transfer(leo, bo, cents(90))))
    yield from service(4, four, maya, jo, 10)
    yield expect(
        group.suggests(
            transfer(jo, maya, cents(20)),
            transfer(leo, maya, cents(60)),
            transfer(leo, bo, cents(60)),
        )
    )
    yield from service(5, four, jo, maya, 20)
    yield expect(
        leo.owes(cents(150)),
        group.suggests(
            transfer(leo, maya, cents(30)),
            transfer(leo, jo, cents(90)),
            transfer(leo, bo, cents(30)),
        ),
    )
    yield from service(6, four, leo, jo, 60)
    yield expect(
        group.has_payment_total(cents(10160)), group.everyone_is_settled(), group.suggests()
    )


@scenario(id="fees.extra_cent", start=circle("Club", members=three))
def case_three_one_more() -> Steps:
    """At $1.21, a penny to Jo and two cents to Leo settle the club."""
    yield from supplies()
    yield from service(1, three, jo, maya, 10000, fee=121)
    yield expect(group.suggests(transfer(maya, jo, cents(41)), transfer(leo, jo, cents(40))))
    yield from service(2, three, leo, jo, 1, fee=121)
    yield expect(group.suggests(transfer(maya, jo, cents(40)), transfer(maya, leo, cents(42))))
    yield from service(3, three, maya, leo, 2, fee=121)
    yield expect(
        group.has_payment_total(cents(10003)),
        group.has_payment_total(cents(1), sender=leo, recipient=jo),
        group.has_payment_total(cents(2), sender=maya, recipient=leo),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="fees.cent_less", start=circle("Club", members=three))
def case_three_one_less() -> Steps:
    """At $1.19, four more payments settle the same purchases."""
    yield from supplies()
    yield from service(1, three, jo, maya, 10000, fee=119)
    yield expect(group.suggests(transfer(maya, jo, cents(40)), transfer(leo, jo, cents(39))))
    yield from service(2, three, maya, jo, 39, fee=119)
    yield expect(group.suggests(transfer(leo, maya, cents(78))))
    yield from service(3, three, leo, maya, 78, fee=119)
    yield expect(group.suggests(transfer(maya, leo, cents(40)), transfer(jo, leo, cents(40))))
    yield from service(4, three, maya, leo, 1, fee=119)
    yield expect(group.suggests(transfer(jo, maya, cents(40)), transfer(jo, leo, cents(40))))
    yield from service(5, three, jo, leo, 1, fee=119)
    yield expect(
        group.has_payment_total(cents(10119)),
        group.has_payment_total(cents(2), recipient=leo),
        group.everyone_is_settled(),
        group.suggests(),
    )
