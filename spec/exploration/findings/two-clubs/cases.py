"""Six teammates buy swimming caps and running vests in two Circles.

The teammates agree on the bank transfers outside Tabacus. Where a
transfer covers both orders, they record only each Circle's portion.
Matching payment IDs in the stories refer to one such transfer.
"""

from casebook import (
    Expectations,
    GroupedSteps,
    RecordedAction,
    Steps,
    Transfer,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    scenario,
    transfer,
)

mates = tuple(member(n, id=i) for i, n in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Flo"), 1))
ana, bo, cy, dev, eli, flo = mates
clubs = {"swim": circle("Swimming", members=mates), "run": circle("Running", members=mates)}
swim, run = in_group("swim"), in_group("run")
saturday = day("2026-10-10")
noon = instant("2026-10-10 12:00Z")
evening = instant("2026-10-10 18:00Z")
ten, twenty, thirty, forty = dollars(10), dollars(20), dollars(30), dollars(40)
caps = (
    expense("caps")
    .charge(
        dollars(90),
        on=saturday,
        paid_by={dev: twenty, eli: thirty, flo: forty},
        split={ana: 2, bo: 3, cy: 4},
    )
    .recorded_by(dev, at=noon)
)
vests = (
    expense("vests")
    .charge(
        dollars(90),
        on=saturday,
        paid_by={dev: thirty, eli: forty, flo: twenty},
        split={ana: 4, bo: 2, cy: 3},
    )
    .recorded_by(eli, at=noon)
)
cap_list = (transfer(ana, dev, twenty), transfer(bo, eli, thirty), transfer(cy, flo, forty))
vest_list = (transfer(ana, eli, forty), transfer(bo, flo, twenty), transfer(cy, dev, thirty))


def orders() -> GroupedSteps:
    yield swim(caps)
    yield run(vests)
    yield swim(expect(group.suggests(*cap_list), group.has_payment_count(0)))
    yield run(expect(group.suggests(*vest_list), group.has_payment_count(0)))


def paid(t: Transfer) -> RecordedAction:
    ref = f"{t.sender.name}-{t.recipient.name}"
    return t.sender.pays(t.recipient, t.amount, on=saturday, id=ref).recorded_by(
        t.sender, at=evening
    )


def settled(rows: tuple[Transfer, ...], total: int) -> Expectations:
    """Each directed pair pays only once per Circle on these routes."""
    return expect(
        group.has_payment_count(len(rows)),
        group.has_payment_total(dollars(total)),
        *(group.has_payment_total(t.amount, sender=t.sender, recipient=t.recipient) for t in rows),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="clubs.five", start=clubs)
def case_five() -> GroupedSteps:
    """Three bank transfers cover both orders. Ana and Cy send Eli $10 each to finish."""
    yield from orders()
    vests_too = (transfer(ana, dev, thirty), transfer(bo, eli, twenty), transfer(cy, flo, twenty))
    yield swim(paid(cap_list[0]).with_note("Ana sent Dev $50. She counts $20 for swimming."))
    yield run(
        paid(vests_too[0]).focus_on(
            ana, note="The other $30 is for running. Ana had no suggestion to pay Dev here."
        )
    )
    yield run(
        expect(
            ana.owes(ten),
            dev.is_settled(),
            group.suggests(
                transfer(ana, eli, ten), transfer(bo, flo, twenty), transfer(cy, eli, thirty)
            ),
        )
    )
    yield swim(paid(cap_list[1]).with_note("Bo sent Eli $50 for both clubs."))
    yield run(paid(vests_too[1]))
    yield swim(paid(cap_list[2]).with_note("Cy sent Flo $60 for both clubs."))
    yield run(paid(vests_too[2]))
    rest = (transfer(ana, eli, ten), transfer(cy, eli, ten))
    yield swim(settled(cap_list, 90))
    yield run(
        expect(
            group.has_payment_count(3),
            group.has_payment_total(dollars(70)),
            eli.can_collect(twenty),
            group.suggests(*rest),
        )
    )
    for t in rest:
        yield run(paid(t))
    yield run(settled(vests_too + rest, 90))


@scenario(id="clubs.six", start=clubs)
def case_six() -> GroupedSteps:
    """Both clubs follow their shortest lists. All six payments go between different pairs."""
    yield from orders()
    yield swim(paid(cap_list[0]))
    yield run(paid(vest_list[0]).focus_on(ana, note="Ana pays Dev for caps and Eli for vests."))
    for t in cap_list[1:]:
        yield swim(paid(t))
    for t in vest_list[1:]:
        yield run(paid(t))
    yield swim(settled(cap_list, 90))
    yield run(settled(vest_list, 90))


combined = (
    transfer(ana, flo, dollars(60)),
    transfer(bo, dev, dollars(50)),
    transfer(cy, eli, dollars(70)),
)


@scenario(id="clubs.together", start=circle("One club", members=mates))
def case_together() -> Steps:
    """With both purchases in one Circle from the outset, three transfers settle the order."""
    yield caps
    yield vests.focus_on(flo)
    yield expect(group.suggests(*combined))
    for t in combined:
        yield paid(t)
    yield settled(combined, 180)


@scenario(id="clubs.three", start=clubs)
def case_three() -> GroupedSteps:
    """The same $180 in three transfers leaves Flo sending $20 and collecting $20."""
    yield from orders()
    swim_parts = (transfer(ana, flo, twenty), transfer(bo, dev, thirty), transfer(cy, eli, forty))
    run_parts = (transfer(ana, flo, forty), transfer(bo, dev, twenty), transfer(cy, eli, thirty))
    yield swim(paid(swim_parts[0]).with_note("Ana sent Flo $60, counting $20 for swimming."))
    yield run(
        paid(run_parts[0]).focus_on(flo, note="The $40 for running is twice Flo’s advance here.")
    )
    for i in (1, 2):
        yield swim(paid(swim_parts[i]))
        yield run(paid(run_parts[i]))
    to_flo = (transfer(dev, flo, ten), transfer(eli, flo, ten))
    from_flo = (transfer(flo, dev, ten), transfer(flo, eli, ten))
    for select in (swim, run):
        yield select(
            expect(
                group.has_payment_count(3),
                group.has_payment_total(dollars(90)),
                ana.is_settled(),
                bo.is_settled(),
                cy.is_settled(),
            )
        )
    yield swim(expect(flo.can_collect(twenty), group.suggests(*to_flo)))
    yield run(expect(flo.owes(twenty), group.suggests(*from_flo)))
    for t in to_flo:
        yield swim(paid(t))
    for t in from_flo:
        yield run(paid(t))
    yield swim(settled(swim_parts + to_flo, 110))
    yield run(settled(run_parts + from_flo, 110))
