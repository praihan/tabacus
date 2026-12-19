"""Observed payments when a bank instruction outlasts a partial-payment tie."""

from casebook import (
    Member,
    Money,
    RecordedAction,
    Steps,
    cents,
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
    transfer,
)

ana, bo, cy, dev = (member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
club = circle("Concert tickets", members=(ana, bo, cy, dev))
friday, saturday = day("2026-12-11"), day("2026-12-12")


def friday_entries(cy: Member, dev: Member) -> Steps:
    yield dev.pays_for("ana-ticket", dollars(100), on=friday, split={ana: 1}).recorded_by(
        dev, at=instant("2026-12-11 12:00Z")
    )
    yield cy.pays_for("bo-tickets", dollars(200), on=friday, split={bo: 1}).recorded_by(
        cy, at=instant("2026-12-11 12:05Z")
    )
    yield expect(group.suggests(transfer(ana, dev, dollars(100)), transfer(bo, cy, dollars(200))))
    yield bo.pays(cy, dollars(100), on=friday, id="first-half").recorded_by(
        bo, at=instant("2026-12-11 18:00Z")
    )


def friday_payments() -> Steps:
    yield from friday_entries(cy, dev)
    yield expect(group.suggests(transfer(ana, cy, dollars(100)), transfer(bo, dev, dollars(100))))


def bank_transfer() -> RecordedAction:
    return bo.pays(cy, dollars(100), on=saturday, id="second-half").recorded_by(
        bo, at=instant("2026-12-12 18:00Z")
    )


@scenario(id="tickets.scheduled_and_refreshed", start=club)
def case_scheduled_and_refreshed() -> Steps:
    """Ana pays Cy and Bo's scheduled transfer leaves Cy forwarding $100 to Dev."""
    yield from friday_payments()
    yield (
        ana.pays(cy, dollars(100), on=saturday, id="ana-ticket")
        .recorded_by(ana, at=instant("2026-12-12 12:00Z"))
        .with_note("Ana pays Cy while Bo’s second payment is still scheduled.")
    )
    yield expect(group.suggests(transfer(bo, dev, dollars(100))))
    yield bank_transfer().focus_on(cy, note="Bo’s bank payment leaves Cy owing Dev $100.")
    yield expect(
        payment("first-half").has_amount(dollars(100)),
        group.suggests(transfer(cy, dev, dollars(100))),
        cy.owes(dollars(100)),
    )
    yield cy.pays(dev, dollars(100), on=saturday, id="forward").recorded_by(
        cy, at=instant("2026-12-12 19:00Z")
    )
    yield expect(
        group.everyone_is_settled(), group.has_payment_total(dollars(100), sender=cy, recipient=dev)
    )


@scenario(id="tickets.keep_scheduled_recipient", start=club)
def case_original_recipients() -> Steps:
    """Keeping both original recipients settles the group with the scheduled transfer."""
    yield from friday_payments()
    yield (
        ana.pays(dev, dollars(100), on=saturday, id="ana-ticket")
        .recorded_by(ana, at=instant("2026-12-12 12:00Z"))
        .with_note("Ana pays Dev while Bo’s second payment is still scheduled.")
    )
    yield expect(group.suggests(transfer(bo, cy, dollars(100))))
    yield bank_transfer().focus_on(cy, note="The same scheduled transfer now settles everyone.")
    yield expect(group.everyone_is_settled(), group.has_payment_count(0, sender=cy))


@scenario(id="tickets.bank_record_before_refresh", start=club)
def case_bank_record_first() -> Steps:
    """Once the scheduled transfer is recorded, Ana is asked to pay Dev."""
    yield from friday_payments()
    yield bank_transfer()
    yield expect(group.suggests(transfer(ana, dev, dollars(100))))
    yield ana.pays(dev, dollars(100), on=saturday, id="ana-ticket").recorded_by(
        ana, at=instant("2026-12-12 19:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="tickets.both_use_refreshed_plan", start=club)
def case_both_use_refreshed_plan() -> Steps:
    """If Bo can redirect his last $100 to Dev, the refreshed instructions also settle."""
    yield from friday_payments()
    yield ana.pays(cy, dollars(100), on=saturday, id="ana-ticket").recorded_by(
        ana, at=instant("2026-12-12 12:00Z")
    )
    yield bo.pays(dev, dollars(100), on=saturday, id="second-half").recorded_by(
        bo, at=instant("2026-12-12 18:00Z")
    )
    yield expect(group.everyone_is_settled())


cy_later, dev_earlier = member("Cy", id=4), member("Dev", id=3)


@scenario(
    id="tickets.scheduled_other_member_order",
    start=circle("Concert tickets", members=(ana, bo, cy_later, dev_earlier)),
)
def case_other_member_order() -> Steps:
    """With the creditor IDs exchanged, Friday's half payment keeps both recipients."""
    yield from friday_entries(cy_later, dev_earlier)
    yield expect(
        group.suggests(
            transfer(ana, dev_earlier, dollars(100)), transfer(bo, cy_later, dollars(100))
        )
    )


eli = member("Eli", id=5)
shop = circle("Equipment", members=(ana, bo, cy, dev, eli))
purchase = expense("equipment")
cards = {cy: dollars(40), dev: cents(9_999), eli: dollars(100)}
paid_by_bo = bo.pays(dev, cents(9_999), on=saturday, id="scheduled").recorded_by(
    dev, at=instant("2026-12-12 09:00Z")
)


def checkout(amount: Money) -> Steps:
    """Bo schedules Dev's payment for Saturday and records only what he sent Cy."""
    yield purchase.charge(
        cents(23_999), on=friday, paid_by=cards, split={ana: 12_000, bo: 11_999}
    ).recorded_by(cy, at=instant("2026-12-11 10:00Z"))
    yield expect(
        purchase.has_shares({ana: dollars(120), bo: cents(11_999)}),
        purchase.has_contributions(cards),
        group.suggests(
            transfer(ana, cy, dollars(20)),
            transfer(ana, eli, dollars(100)),
            transfer(bo, cy, dollars(20)),
            transfer(bo, dev, cents(9_999)),
        ),
    )
    yield (
        bo.pays(cy, amount, on=friday, id="first")
        .recorded_by(bo, at=instant("2026-12-11 11:00Z"))
        .with_note("The $99.99 to Dev is scheduled at the bank for tomorrow.")
    )


def ana_pays(cy_amount: Money, other: Member, rest: Money) -> Steps:
    """Ana follows the plan after Bo's first payment."""
    yield ana.pays(cy, cy_amount, on=friday, id="ana-cy").recorded_by(
        ana, at=instant("2026-12-11 12:00Z")
    )
    yield ana.pays(other, rest, on=friday, id="ana-rest").recorded_by(
        ana, at=instant("2026-12-11 12:01Z")
    )
    yield expect(
        ana.is_settled(),
        group.has_payment_count(2, sender=ana),
        group.has_payment_total(dollars(120), sender=ana),
    )
    yield paid_by_bo.focus_on(dev, note="The bank sends Bo's scheduled $99.99 to Dev.")
    yield expect(
        group.has_payment_count(4),
        group.has_payment_total(cents(9_999), sender=bo, recipient=dev),
    )


@scenario(id="equipment.penny_short", start=shop)
def case_penny_short() -> Steps:
    """Bo's $19.99 leaves Dev forwarding the entire $99.99 bank payment to Eli."""
    yield from checkout(cents(1_999))
    yield expect(
        group.has_payment_total(cents(1_999)),
        group.suggests(
            transfer(ana, cy, cents(2_001)),
            transfer(ana, dev, cents(9_999)),
            transfer(bo, eli, dollars(100)),
        ),
    )
    yield from ana_pays(cents(2_001), dev, cents(9_999))
    yield expect(
        group.has_payment_total(cents(23_998)),
        group.has_payment_total(cents(19_998), recipient=dev),
        cy.is_settled(),
        dev.owes(cents(9_999)),
        bo.owes(cents(1)),
        eli.can_collect(dollars(100)),
        group.suggests(transfer(bo, eli, cents(1)), transfer(dev, eli, cents(9_999))),
    )
    yield bo.pays(eli, cents(1), on=saturday, id="last-cent").recorded_by(
        bo, at=instant("2026-12-12 10:00Z")
    )
    yield dev.pays(eli, cents(9_999), on=saturday, id="forward").recorded_by(
        dev, at=instant("2026-12-12 10:05Z")
    )
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(33_998)),
        group.has_payment_total(cents(9_999), sender=dev, recipient=eli),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="equipment.two_cents_short", start=shop)
def case_two_cents_short() -> Steps:
    """Paying a cent less leaves Bo two cents to send and Dev nothing to forward."""
    yield from checkout(cents(1_998))
    yield expect(
        group.has_payment_total(cents(1_998)),
        group.suggests(
            transfer(ana, cy, dollars(20)),
            transfer(ana, eli, dollars(100)),
            transfer(bo, cy, cents(2)),
            transfer(bo, dev, cents(9_999)),
        ),
    )
    yield from ana_pays(dollars(20), eli, dollars(100))
    yield expect(
        group.has_payment_total(cents(23_997)),
        dev.is_settled(),
        group.suggests(transfer(bo, cy, cents(2))),
    )
    yield bo.pays(cy, cents(2), on=saturday, id="last-two").recorded_by(
        bo, at=instant("2026-12-12 10:00Z")
    )
    yield expect(
        group.has_payment_count(5),
        group.has_payment_total(cents(23_999)),
        group.has_payment_count(0, sender=dev),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="equipment.full", start=shop)
def case_full_amount() -> Steps:
    """Sending exactly $20 to Cy lets Saturday's payment settle everyone."""
    yield from checkout(dollars(20))
    yield expect(
        group.has_payment_total(dollars(20)),
        group.suggests(
            transfer(ana, cy, dollars(20)),
            transfer(ana, eli, dollars(100)),
            transfer(bo, dev, cents(9_999)),
        ),
    )
    yield from ana_pays(dollars(20), eli, dollars(100))
    yield expect(
        group.has_payment_total(cents(23_999)),
        group.has_payment_count(0, sender=dev),
        group.everyone_is_settled(),
        group.suggests(),
    )


flo, gil = member("Flo", id=6), member("Gil", id=7)
smaller_cards = (cy, dev, eli, flo)
workshop = circle("Workshop", members=(ana, bo, *smaller_cards, gil))
tools = expense("tools")
contributions = {person: dollars(20) for person in smaller_cards} | {gil: cents(7_001)}


def send_test_penny() -> Steps:
    """Bo sends a test penny to Gil and schedules the other $70. Ana checks again."""
    yield tools.charge(
        cents(15_001), on=friday, paid_by=contributions, split={ana: 7, bo: 8}
    ).recorded_by(cy, at=instant("2026-12-11 09:00Z"))
    yield expect(
        tools.has_shares({ana: dollars(70), bo: cents(8_001)}),
        tools.has_contributions(contributions),
        group.suggests(
            transfer(ana, cy, dollars(10)),
            *(transfer(ana, p, dollars(20)) for p in smaller_cards[1:]),
            transfer(bo, cy, dollars(10)),
            transfer(bo, gil, cents(7_001)),
        ),
    )
    yield (
        bo.pays(gil, cents(1), on=friday, id="test")
        .recorded_by(bo, at=instant("2026-12-11 10:00Z"))
        .with_note("Bo schedules the other $70 to Gil for tomorrow.")
    )
    yield expect(
        group.suggests(
            transfer(ana, gil, dollars(70)), *(transfer(bo, p, dollars(20)) for p in smaller_cards)
        )
    )
    yield ana.pays(gil, dollars(70), on=friday, id="ana").recorded_by(
        ana, at=instant("2026-12-11 11:00Z")
    )
    yield expect(
        gil.is_settled(),
        ana.is_settled(),
        bo.owes(dollars(80)),
        group.suggests(*(transfer(bo, p, dollars(20)) for p in smaller_cards)),
    )


@scenario(id="tools.sent", start=workshop)
def case_bank_sends() -> Steps:
    """Gil has to forward money to all four other cardholders."""
    yield from send_test_penny()
    yield (
        bo.pays(gil, dollars(70), on=saturday, id="scheduled")
        .recorded_by(bo, at=instant("2026-12-12 09:00Z"))
        .focus_on(gil)
    )
    amounts = (10, 20, 20, 20)
    yield expect(
        gil.owes(dollars(70)),
        bo.owes(dollars(10)),
        group.has_payment_total(cents(14_001), recipient=gil),
        group.suggests(
            transfer(bo, cy, dollars(10)),
            *(transfer(gil, p, dollars(v)) for p, v in zip(smaller_cards, amounts, strict=True)),
        ),
    )
    yield bo.pays(cy, dollars(10), on=saturday, id="bo").recorded_by(
        bo, at=instant("2026-12-12 10:00Z")
    )
    for p, v in zip(smaller_cards, amounts, strict=True):
        yield gil.pays(p, dollars(v), on=saturday, id=p.name).recorded_by(
            gil, at=instant("2026-12-12 11:00Z")
        )
    yield expect(
        group.has_payment_count(8),
        group.has_payment_total(cents(22_001)),
        group.has_payment_count(4, sender=gil),
        group.has_payment_total(dollars(70), sender=gil),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="tools.cancelled", start=workshop)
def case_bank_cancels() -> Steps:
    """Bo cancels the scheduled $70 and pays all four remaining cardholders instead."""
    yield from send_test_penny()
    for p in smaller_cards:
        entry = bo.pays(p, dollars(20), on=saturday, id=p.name).recorded_by(
            bo, at=instant("2026-12-12 09:00Z")
        )
        yield entry.focus_on(gil) if p == cy else entry
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(15_001)),
        group.has_payment_count(0, sender=gil),
        group.has_payment_total(cents(7_001), recipient=gil),
        group.everyone_is_settled(),
        group.suggests(),
    )


# Six $100 seats. Dev also covers the $1 booking fee on Gil's card.
hal, ivy, jo, kim, lee = (
    member(name, id=i) for i, name in enumerate(("Hal", "Ivy", "Jo", "Kim", "Lee"), 8)
)
buyers = (ana, bo, cy, dev, eli, flo)
organizers = (gil, hal, ivy, jo, kim, lee)
tour = circle("Theatre", members=(*buyers, *organizers))
hundred = dollars(100)
shares = {p: 101 if p == dev else 100 for p in buyers}
costs = {p: dollars(v) for p, v in shares.items()}


def order() -> Steps:
    """The $1 test payment makes every remaining balance the same size."""
    seats = expense("tour")
    cards = {p: dollars(101) if p == gil else hundred for p in organizers}
    yield seats.charge(dollars(601), on=friday, paid_by=cards, split=shares).recorded_by(
        gil, at=instant("2026-12-11 10:00Z")
    )
    yield expect(
        seats.has_contributions(cards),
        seats.has_shares(costs),
        group.suggests(
            transfer(ana, hal, hundred),
            transfer(bo, ivy, hundred),
            transfer(cy, jo, hundred),
            transfer(dev, gil, dollars(101)),
            transfer(eli, kim, hundred),
            transfer(flo, lee, hundred),
        ),
    )
    yield dev.pays(gil, dollars(1), on=friday, id="test").recorded_by(
        dev, at=instant("2026-12-11 10:01Z")
    )
    yield expect(
        group.suggests(*(transfer(a, b, hundred) for a, b in zip(buyers, organizers, strict=True)))
    )


def arrive(number: int, sender: Member, recipient: Member) -> RecordedAction:
    """The number counts arrivals including the buyer's $1 test."""
    return sender.pays(recipient, hundred, on=friday, id=f"arrival-{number}").recorded_by(
        sender, at=instant(f"2026-12-11 10:{number:02d}Z")
    )


type Arrival = tuple[Member, Member, int, tuple[tuple[Member, Member], ...]]


def queue(arrivals: tuple[Arrival, ...], *, focus_at: int = 3) -> Steps:
    """Record each arrival and check the whole plan available for new bank instructions."""
    for number, (sender, recipient, seen, after) in enumerate(arrivals, 2):
        action = arrive(number, sender, recipient).with_note(
            f"{sender.name} queued this payment using list {seen}."
        )
        yield action.focus_on(hal) if number == focus_at else action
        yield expect(group.suggests(*(transfer(a, b, hundred) for a, b in after)))


@scenario(id="tour.delayed", start=tour)
def case_bank_queue() -> Steps:
    """A $601 order moves $1,301 when payments take up to three other arrivals to clear."""
    yield from order()
    # Each row names the list used at scheduling time and the entire list after arrival.
    # List 0 is the opening plan. List 1 follows Dev's test.
    arrivals = (
        (ana, hal, 0, ((bo, gil), (cy, ivy), (dev, jo), (eli, kim), (flo, lee))),
        (bo, hal, 1, ((cy, gil), (dev, ivy), (eli, jo), (flo, kim), (hal, lee))),
        (cy, jo, 0, ((dev, gil), (eli, ivy), (flo, kim), (hal, lee))),
        (dev, jo, 2, ((eli, gil), (flo, ivy), (hal, kim), (jo, lee))),
        (eli, jo, 3, ((flo, gil), (hal, ivy), (jo, kim), (jo, lee))),
        (jo, kim, 6, ((flo, gil), (hal, ivy), (jo, lee))),
        (flo, kim, 4, ((hal, gil), (jo, ivy), (kim, lee))),
        (hal, kim, 5, ((jo, gil), (kim, ivy), (kim, lee))),
        (kim, lee, 9, ((jo, gil), (kim, ivy))),
        (jo, lee, 7, ((kim, gil), (lee, ivy))),
        (kim, ivy, 10, ((lee, gil),)),
        (lee, ivy, 11, ((ivy, gil),)),
        (ivy, gil, 13, ()),
    )
    yield from queue(arrivals)
    yield expect(
        *(group.has_payment_total(costs[p], sender=p) for p in buyers),
        *(
            group.has_payment_total(dollars(v), sender=p)
            for p, v in zip(organizers, (0, 100, 100, 200, 200, 100), strict=True)
        ),
        group.has_payment_count(14),
        group.has_payment_total(dollars(1301)),
        group.everyone_is_settled(),
    )


@scenario(id="tour.immediate", start=tour)
def case_immediate() -> Steps:
    """The same buyers send in the same order, each recording immediately."""
    yield from order()
    remaining = tuple(transfer(a, b, hundred) for a, b in zip(buyers, organizers, strict=True))
    for number, t in enumerate(remaining, 2):
        action = arrive(number, t.sender, t.recipient)
        yield action.focus_on(hal) if number == 3 else action
        yield expect(group.suggests(*remaining[number - 1 :]))
    yield expect(
        *(group.has_payment_total(costs[p], sender=p) for p in buyers),
        *(group.has_payment_count(0, sender=p) for p in organizers),
        group.has_payment_count(7),
        group.has_payment_total(dollars(601)),
        group.everyone_is_settled(),
    )


@scenario(id="tour.one_between", start=tour)
def case_short_queue() -> Steps:
    """Even one intervening record per payment can send $500 through five organizers."""
    yield from order()
    arrivals = (
        (ana, hal, 0, ((bo, gil), (cy, ivy), (dev, jo), (eli, kim), (flo, lee))),
        (bo, hal, 1, ((cy, gil), (dev, ivy), (eli, jo), (flo, kim), (hal, lee))),
        (cy, ivy, 2, ((dev, gil), (eli, jo), (flo, kim), (hal, lee))),
        (dev, ivy, 3, ((eli, gil), (flo, jo), (hal, kim), (ivy, lee))),
        (eli, jo, 4, ((flo, gil), (hal, kim), (ivy, lee))),
        (flo, jo, 5, ((hal, gil), (ivy, kim), (jo, lee))),
        (hal, kim, 6, ((ivy, gil), (jo, lee))),
        (ivy, kim, 7, ((jo, gil), (kim, lee))),
        (jo, lee, 8, ((kim, gil),)),
        (kim, lee, 9, ((lee, gil),)),
        (lee, gil, 11, ()),
    )
    yield from queue(arrivals)
    yield expect(
        *(group.has_payment_total(costs[p], sender=p) for p in buyers),
        group.has_payment_count(0, sender=gil),
        *(group.has_payment_total(hundred, sender=p) for p in (hal, ivy, jo, kim, lee)),
        group.has_payment_count(12),
        group.has_payment_total(dollars(1101)),
        group.everyone_is_settled(),
    )


# Five seats. Eli can queue a payment to Lee on list 1 and wait while four others post.
matinee_buyers = (ana, bo, cy, dev, eli)
matinee_cards = (hal, ivy, jo, kim, lee)
matinee = circle("Matinee", members=(*matinee_buyers, *matinee_cards))


def matinee_order() -> Steps:
    """The $1 booking fee is on Kim's card this time."""
    order = expense("matinee")
    weights = {p: 101 if p == ana else 100 for p in matinee_buyers}
    paid = {p: dollars(101) if p == kim else hundred for p in matinee_cards}
    yield order.charge(dollars(501), on=friday, paid_by=paid, split=weights).recorded_by(
        kim, at=instant("2026-12-11 10:00Z")
    )
    yield expect(
        order.has_contributions(paid),
        order.has_shares({p: dollars(w) for p, w in weights.items()}),
        group.suggests(
            transfer(ana, kim, dollars(101)),
            transfer(bo, hal, hundred),
            transfer(cy, ivy, hundred),
            transfer(dev, jo, hundred),
            transfer(eli, lee, hundred),
        ),
    )
    yield ana.pays(kim, dollars(1), on=friday, id="test").recorded_by(
        ana, at=instant("2026-12-11 10:01Z")
    )
    yield expect(
        group.suggests(
            *(transfer(a, b, hundred) for a, b in zip(matinee_buyers, matinee_cards, strict=True))
        )
    )


matinee_start: tuple[Arrival, ...] = (
    (ana, hal, 1, ((bo, ivy), (cy, jo), (dev, kim), (eli, lee))),
    (bo, hal, 0, ((cy, ivy), (dev, jo), (eli, kim), (hal, lee))),
    (cy, jo, 1, ((dev, ivy), (eli, kim), (hal, lee))),
    (dev, jo, 0, ((eli, ivy), (hal, kim), (jo, lee))),
)


def matinee_totals(kim_sends: int) -> Steps:
    """Every buyer covers their own ticket. The only additional sender can be Kim."""
    yield expect(
        group.has_payment_count(8 + kim_sends),
        group.has_payment_total(dollars(701 + 100 * kim_sends)),
        group.has_payment_total(dollars(101), sender=ana),
        *(group.has_payment_total(hundred, sender=p) for p in (bo, cy, dev, eli, hal, jo)),
        group.has_payment_total(dollars(100 * kim_sends), sender=kim),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="matinee.early", start=matinee)
def case_queue_early() -> Steps:
    """Hal and Jo both send Kim $100. Kim pays Ivy with the extra $100."""
    yield from matinee_order()
    yield from queue(
        (
            *matinee_start,
            (eli, lee, 1, ((hal, ivy), (jo, kim))),
            (hal, kim, 5, ((jo, ivy),)),
            (jo, kim, 6, ((kim, ivy),)),
            (kim, ivy, 8, ()),
        ),
        focus_at=6,
    )
    yield from matinee_totals(1)


@scenario(id="matinee.wait", start=matinee)
def case_queue_late() -> Steps:
    """Eli queues after the other four buyers pay. Hal and Jo pay different cards."""
    yield from matinee_order()
    yield from queue(
        (
            *matinee_start,
            (eli, ivy, 5, ((hal, kim), (jo, lee))),
            (hal, kim, 5, ((jo, lee),)),
            (jo, lee, 6, ()),
        ),
        focus_at=6,
    )
    yield from matinee_totals(0)
