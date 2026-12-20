"""The notes say when money moved. Payment dates have day precision only."""

from casebook import (
    Member,
    RecordedAction,
    Steps,
    Transfer,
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

ana, bo, eli, cy, flo, dev, gus, hal = (
    member(name, id=i)
    for i, name in enumerate(("Ana", "Bo", "Eli", "Cy", "Flo", "Dev", "Gus", "Hal"), 1)
)
concert = circle("Concert", members=(ana, bo, eli, cy, flo, dev, gus, hal))
saturday = day("2026-10-10")
fare = dollars(100)
ana_flo = transfer(ana, flo, fare)
bo_flo = transfer(bo, flo, fare)
ana_eli = transfer(ana, eli, fare)
cy_gus = transfer(cy, gus, fare)
dev_hal = transfer(dev, hal, fare)
flo_gus = transfer(flo, gus, fare)
gus_hal = transfer(gus, hal, fare)
hal_eli = transfer(hal, eli, fare)
flo_eli = transfer(flo, eli, fare)
cy_eli = transfer(cy, eli, fare)
dev_eli = transfer(dev, eli, fare)
fix = expense("bo").correct_charge(fare).recorded_by(eli, at=instant("2026-10-10 10:02Z"))


def post(row: Transfer, minute: int) -> RecordedAction:
    return row.sender.pays(row.recipient, row.amount, on=saturday, id=row.sender.name).recorded_by(
        row.sender, at=instant(f"2026-10-10 10:{minute:02d}Z")
    )


def tickets() -> Steps:
    for i, row in enumerate((ana_flo, transfer(bo, eli, cents(10001)), cy_gus, dev_hal)):
        buyer = row.sender
        card = row.recipient
        yield card.pays_for(
            buyer.name.lower(), row.amount, on=saturday, split={buyer: 1}
        ).recorded_by(card, at=instant(f"2026-10-10 09:5{i}Z"))
    yield expect(
        group.suggests(ana_flo, transfer(bo, eli, cents(10001)), cy_gus, dev_hal),
        group.has_payment_count(0),
    )


def delayed() -> Steps:
    yield from tickets()
    yield fix.with_note(
        "Ana sent Flo $100 at 10:01. Before she logs it, Eli takes a penny off Bo’s ticket."
    )
    yield expect(group.suggests(ana_eli, bo_flo, cy_gus, dev_hal))
    yield post(bo_flo, 3)
    yield expect(group.suggests(ana_eli, cy_gus, dev_hal), flo.is_settled())
    yield post(ana_flo, 5).with_note(
        "Cy sent Gus $100 at 10:04. Ana now records her earlier transfer."
    )
    yield expect(
        group.has_payment_count(2),
        group.has_payment_total(dollars(200), recipient=flo),
        flo.owes(fare),
        group.suggests(cy_eli, flo_gus, dev_hal),
    )


def done() -> Steps:
    yield expect(
        *(group.has_payment_total(fare, sender=buyer) for buyer in (ana, bo, cy, dev)),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="tickets.forward", start=concert)
def case_forward() -> Steps:
    """Flo, Gus and Hal each forward $100 as soon as their balance asks for it."""
    yield from delayed()
    yield post(flo_gus, 6).focus_on(
        flo,
        note="Flo follows her current suggestion. Cy’s $100 to Gus is still missing from the ledger.",
    )
    yield expect(group.suggests(cy_eli, dev_hal), flo.is_settled(), gus.is_settled())
    yield post(cy_gus, 8).with_note("Dev sent Hal $100 at 10:07. Cy records his 10:04 payment.")
    yield expect(gus.owes(fare), group.suggests(dev_eli, gus_hal))
    yield post(gus_hal, 9)
    yield expect(hal.is_settled(), group.suggests(dev_eli))
    yield post(dev_hal, 10).with_note("Dev records his 10:07 payment.")
    yield expect(hal.owes(fare), group.suggests(hal_eli))
    yield post(hal_eli, 11)
    yield from done()
    yield expect(
        group.has_payment_count(7),
        group.has_payment_total(dollars(700)),
        *(group.has_payment_total(fare, sender=m) for m in (flo, gus, hal)),
        *(group.has_payment_total(dollars(200), recipient=m) for m in (flo, gus, hal)),
        group.has_payment_total(fare, recipient=eli),
    )


@scenario(id="tickets.wait", start=concert)
def case_wait() -> Steps:
    """Flo waits for the ticket buyers to record their payments and pays Eli once."""
    yield from delayed()
    yield post(cy_gus, 8).with_note(
        "Dev sent Hal $100 at 10:07. Cy records his 10:04 payment before Flo forwards anything."
    )
    yield expect(group.suggests(flo_eli, dev_hal))
    yield post(dev_hal, 10).with_note("Dev records his 10:07 payment.")
    yield expect(group.suggests(flo_eli), flo.owes(fare), gus.is_settled(), hal.is_settled())
    yield post(flo_eli, 11).focus_on(flo)
    yield from done()
    yield expect(
        group.has_payment_count(5),
        group.has_payment_total(dollars(500)),
        group.has_payment_count(1, after=payment("Dev")),
        group.has_payment_total(fare, sender=flo, recipient=eli),
        *(group.has_payment_count(0, sender=m) for m in (gus, hal)),
    )


@scenario(id="tickets.prompt", start=concert)
def case_prompt() -> Steps:
    """Ana logs the first transfer before Eli’s correction. The four buyers settle directly."""
    yield from tickets()
    yield post(ana_flo, 1)
    yield expect(group.suggests(transfer(bo, eli, cents(10001)), cy_gus, dev_hal))
    yield fix.focus_on(flo)
    bo_eli = transfer(bo, eli, fare)
    yield expect(group.suggests(bo_eli, cy_gus, dev_hal), flo.is_settled())
    yield post(bo_eli, 3)
    yield expect(group.suggests(cy_gus, dev_hal))
    yield post(cy_gus, 4)
    yield expect(group.suggests(dev_hal))
    yield post(dev_hal, 7)
    yield from done()
    yield expect(group.has_payment_count(4), group.has_payment_total(dollars(400)))


# The amount Flo owes exceeds all but one of the open credits.
fair = circle("Fair", members=(ana, bo, eli, cy, flo, dev, gus))
dev_flo = transfer(dev, flo, dollars(110))
ana_gus = transfer(ana, gus, dollars(70))
bo_gus = transfer(bo, gus, dollars(10))
ana_pays_eli = transfer(ana, eli, dollars(70))
bo_pays_flo = transfer(bo, flo, dollars(10))
dev_parts = (transfer(dev, eli, dollars(30)), transfer(dev, gus, dollars(80)))
ana_late = post(ana_pays_eli, 18).with_note("Ana records the $70 she sent Eli at 10:15.")


def boxes() -> Steps:
    yield (
        expense("boxes")
        .charge(
            dollars(190),
            on=saturday,
            paid_by={eli: fare, flo: dollars(10), gus: dollars(80)},
            split={ana: 7, bo: 1, dev: 11},
        )
        .recorded_by(eli, at=instant("2026-10-10 09:00Z"))
    )
    yield flo.pays_for("tent", fare, on=saturday, split={cy: 1}).recorded_by(
        flo, at=instant("2026-10-10 09:10Z")
    )
    yield expect(group.suggests(ana_gus, bo_gus, cy_eli, dev_flo))
    yield (
        expense("tent")
        .correct_charge(cents(10001))
        .recorded_by(flo, at=instant("2026-10-10 10:13Z"))
        .with_note("Dev sent Flo $110 at 10:12. He has yet to enter it.")
    )
    cy_to_flo = transfer(cy, flo, cents(10001))
    yield expect(group.suggests(ana_pays_eli, bo_pays_flo, cy_to_flo, *dev_parts))
    yield post(cy_to_flo, 14)
    yield expect(group.suggests(ana_pays_eli, bo_pays_flo, *dev_parts))
    yield post(dev_flo, 16).with_note("Ana sent Eli $70 at 10:15. Dev now records his $110.")
    yield expect(
        ana.owes(dollars(70)),
        bo.owes(dollars(10)),
        flo.owes(fare),
        eli.can_collect(fare),
        gus.can_collect(dollars(80)),
        group.suggests(ana_gus, bo_gus, flo_eli),
    )


def fair_settled() -> Steps:
    yield expect(
        group.everyone_is_settled(),
        group.suggests(),
        group.has_payment_count(6),
        group.has_payment_total(fare, sender=flo),
        group.has_payment_total(dollars(70), sender=ana, recipient=eli),
        group.has_payment_total(dollars(80), recipient=gus),
    )


@scenario(id="fair.forward", start=fair)
def case_fair_forward() -> Steps:
    """Every three-payment plan sends Flo’s $100 to Eli. He already has $70 from Ana."""
    yield from boxes()
    yield post(flo_eli, 17)
    yield expect(eli.is_settled(), group.suggests(ana_gus, bo_gus))
    yield ana_late.focus_on(eli)
    eli_gus = transfer(eli, gus, dollars(70))
    yield expect(eli.owes(dollars(70)), group.suggests(bo_gus, eli_gus))
    yield post(bo_gus, 19)
    yield expect(group.suggests(eli_gus))
    yield post(eli_gus, 20)
    yield from fair_settled()
    yield expect(
        group.has_payment_total(cents(46001)),
        group.has_payment_total(dollars(170), recipient=eli),
        group.has_payment_total(dollars(70), sender=eli),
    )


@scenario(id="fair.wait", start=fair)
def case_fair_wait() -> Steps:
    """Ana’s $70 goes on record before Flo forwards anything. Eli keeps everything he receives."""
    yield from boxes()
    yield ana_late.focus_on(eli)
    bo_to_eli = transfer(bo, eli, dollars(10))
    small = transfer(flo, eli, dollars(20))
    rest = transfer(flo, gus, dollars(80))
    yield expect(eli.can_collect(dollars(30)), group.suggests(bo_to_eli, small, rest))
    yield post(bo_to_eli, 19)
    yield expect(group.suggests(small, rest))
    yield post(small, 20)
    yield expect(group.suggests(rest))
    yield flo.pays(gus, dollars(80), on=saturday, id="flo-rest").recorded_by(
        flo, at=instant("2026-10-10 10:21Z")
    )
    yield from fair_settled()
    yield expect(
        group.has_payment_total(cents(39001)),
        group.has_payment_total(fare, recipient=eli),
        group.has_payment_count(0, sender=eli),
    )


# Bo covers two tickets. Ana, Dev and Gus cover one each.
festival = circle("Festival", members=(ana, bo, eli, cy, flo, dev, gus))
pair = dollars(200)
flo_bo = transfer(flo, bo, pair)
cy_bo = transfer(cy, bo, pair)
eli_ana = transfer(eli, ana, fare)
flo_dev = transfer(flo, dev, fare)
cy_dev = transfer(cy, dev, fare)
fix_last = expense("last").correct_charge(fare).recorded_by(dev, at=instant("2026-10-10 10:02Z"))


def five_tickets() -> Steps:
    yield (
        expense("four")
        .charge(
            dollars(400),
            on=saturday,
            paid_by={ana: fare, bo: pair, gus: fare},
            split={cy: 1, flo: 1},
        )
        .recorded_by(ana, at=instant("2026-10-10 09:50Z"))
    )
    yield dev.pays_for("last", cents(10001), on=saturday, split={eli: 1}).recorded_by(
        dev, at=instant("2026-10-10 09:55Z")
    )
    yield expect(
        group.suggests(transfer(eli, dev, cents(10001)), transfer(cy, ana, fare), cy_gus, flo_bo)
    )


@scenario(id="festival.forward", start=festival)
def case_festival_forward() -> Steps:
    """Three cardholders each collect double. Seven transfers move $900 for $500 of tickets."""
    yield from five_tickets()
    yield fix_last.with_note("Flo sent Bo $200 at 10:01, before Dev corrected Eli’s ticket.")
    yield expect(
        group.suggests(eli_ana, cy_bo, flo_dev, flo_gus),
        bo.can_collect(pair),
        *(m.can_collect(fare) for m in (ana, dev, gus)),
    )
    yield post(cy_bo, 3)
    yield expect(group.suggests(eli_ana, flo_dev, flo_gus))
    yield post(flo_bo, 5).focus_on(bo, note="Eli sent Ana $100 at 10:04. Flo records her $200.")
    bo_ana = transfer(bo, ana, fare)
    bo_dev = transfer(bo, dev, fare)
    eli_gus = transfer(eli, gus, fare)
    yield expect(bo.owes(pair), group.suggests(bo_ana, bo_dev, eli_gus))
    yield post(bo_ana, 6)
    yield expect(group.suggests(bo_dev, eli_gus))
    yield post(eli_ana, 8).with_note("Bo sent Dev $100 at 10:07. Eli records his 10:04 transfer.")
    ana_dev = transfer(ana, dev, fare)
    bo_to_gus = transfer(bo, gus, fare)
    yield expect(ana.owes(fare), group.suggests(ana_dev, bo_to_gus))
    yield post(ana_dev, 9)
    yield expect(group.suggests(bo_to_gus))
    yield (
        bo.pays(dev, fare, on=saturday, id="bo-dev")
        .recorded_by(bo, at=instant("2026-10-10 10:10Z"))
        .with_note("Bo records his 10:07 transfer.")
    )
    dev_gus = transfer(dev, gus, fare)
    yield expect(dev.owes(fare), group.suggests(dev_gus))
    yield post(dev_gus, 11)
    yield expect(
        group.everyone_is_settled(),
        group.suggests(),
        group.has_payment_count(7),
        group.has_payment_total(dollars(900)),
        group.has_payment_total(dollars(400), recipient=bo),
        group.has_payment_total(pair, sender=bo),
        *(group.has_payment_total(pair, recipient=m) for m in (ana, dev)),
        *(group.has_payment_total(fare, sender=m) for m in (ana, dev)),
        group.has_payment_total(fare, recipient=gus),
    )


@scenario(id="festival.prompt", start=festival)
def case_festival_prompt() -> Steps:
    """If Flo enters the $200 before Dev’s correction, four transfers move just $500."""
    yield from five_tickets()
    yield post(flo_bo, 1)
    yield fix_last.focus_on(bo)
    yield expect(bo.is_settled(), group.suggests(eli_ana, cy_dev, cy_gus))
    yield post(eli_ana, 4)
    yield post(cy_dev, 6)
    yield cy.pays(gus, fare, on=saturday, id="cy-gus").recorded_by(
        cy, at=instant("2026-10-10 10:07Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.suggests(),
        group.has_payment_count(4),
        group.has_payment_total(dollars(500)),
        group.has_payment_total(pair, recipient=bo),
        *(group.has_payment_total(fare, recipient=m) for m in (ana, dev, gus)),
    )


# Two seats. A sender can act on a changed suggestion while an earlier
# transfer to a different person still awaits entry.
matinee = circle("Matinee", members=(ana, bo, eli, flo))


def seats() -> Steps:
    yield eli.pays_for("bo", fare, on=saturday, split={bo: 1}).recorded_by(
        eli, at=instant("2026-10-10 09:50Z")
    )
    yield flo.pays_for("ana", cents(10001), on=saturday, split={ana: 1}).recorded_by(
        flo, at=instant("2026-10-10 09:55Z")
    )
    yield expect(group.suggests(transfer(ana, flo, cents(10001)), transfer(bo, eli, fare)))
    yield (
        expense("ana")
        .correct_charge(fare)
        .recorded_by(flo, at=instant("2026-10-10 10:02Z"))
        .with_note("Bo sent Eli $100 at 10:01. Flo now corrects the price of Ana’s seat.")
    )
    yield expect(
        group.suggests(ana_eli, bo_flo), bo.owes(fare), eli.can_collect(fare), flo.can_collect(fare)
    )
    yield post(ana_eli, 3)
    yield expect(
        group.suggests(bo_flo),
        ana.is_settled(),
        eli.is_settled(),
        bo.owes(fare),
        flo.can_collect(fare),
        group.has_payment_count(1),
        group.has_payment_total(fare),
    )


def record_seat(sender: Member, recipient: Member, minute: int) -> RecordedAction:
    return sender.pays(recipient, fare, on=saturday, id=f"entry-{minute}").recorded_by(
        sender, at=instant(f"2026-10-10 10:{minute:02d}Z")
    )


def send_again(sender: Member, first: Member, second: Member, minute: int) -> Steps:
    """The sender pays both friends. The first forwards the money to the second."""
    yield record_seat(sender, first, minute).with_note(
        f"{sender.name} already paid {first.name}. At 10:{minute - 1:02d} "
        f"{sender.name} also sent {second.name} $100. Only the first transfer goes on record."
    )
    yield expect(
        sender.is_settled(),
        first.owes(fare),
        second.can_collect(fare),
        group.suggests(transfer(first, second, fare)),
    )
    yield record_seat(sender, second, minute + 2).with_note(
        f"At 10:{minute + 1:02d} {first.name} sent {second.name} $100. "
        f"{sender.name} now records the second transfer."
    )
    yield expect(
        sender.can_collect(fare),
        first.owes(fare),
        second.is_settled(),
        group.suggests(transfer(first, sender, fare)),
    )


def catch_up(sender: Member, paid: Member, due: Member, minute: int) -> Steps:
    """Post the only missing transfer before anyone else acts on the list."""
    yield record_seat(sender, paid, minute).focus_on(
        sender,
        note=f"{sender.name} enters the earlier transfer to {paid.name} before sending anything else.",
    )
    yield expect(
        group.suggests(transfer(paid, due, fare)),
        sender.is_settled(),
        paid.owes(fare),
        due.can_collect(fare),
    )
    yield record_seat(paid, due, minute + 1)
    yield expect(group.everyone_is_settled(), group.suggests())


@scenario(id="matinee.wait_for_bo", start=matinee)
def case_wait_for_bo() -> Steps:
    """Bo records before sending again. Eli forwards $100 to Flo."""
    yield from seats()
    yield from catch_up(bo, eli, flo, 5)
    yield expect(
        group.has_payment_count(3),
        group.has_payment_total(dollars(300)),
        group.has_payment_count(1, sender=bo),
    )


@scenario(id="matinee.pays_twice", start=matinee)
def case_pays_twice() -> Steps:
    """Bo sends a second $100 before recording the first. Flo ends up paying him back."""
    yield from seats()
    yield from send_again(bo, eli, flo, 5)
    yield from catch_up(eli, flo, bo, 9)
    yield expect(
        group.has_payment_count(5),
        group.has_payment_total(dollars(500)),
        group.has_payment_total(pair, sender=bo),
        group.has_payment_total(fare, sender=flo, recipient=bo),
    )


@scenario(id="matinee.back_to_bo", start=matinee)
def case_back_to_bo() -> Steps:
    """Six more $100 transfers bring back Bo’s suggestion with another $100 awaiting entry."""
    yield from seats()
    yield from send_again(bo, eli, flo, 5)
    yield from send_again(eli, flo, bo, 9)
    yield from send_again(flo, bo, eli, 13)
    yield expect(
        ana.is_settled(),
        group.has_payment_count(7),
        group.has_payment_total(dollars(700)),
        *(group.has_payment_total(pair, sender=m, after=payment("Ana")) for m in (bo, eli, flo)),
        *(group.has_payment_total(pair, recipient=m, after=payment("Ana")) for m in (bo, eli, flo)),
    )
    yield from catch_up(bo, eli, flo, 17)
    yield expect(
        group.has_payment_count(9),
        group.has_payment_total(dollars(900)),
        group.has_payment_count(2, sender=bo, recipient=eli),
    )
