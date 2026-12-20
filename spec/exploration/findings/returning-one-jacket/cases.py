"""A price edit represents the net cost only. The store always refunds Maya's card."""

from casebook import (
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
    named_split,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Home", members=(maya, jo))
household = named_split("household")
usual = household.definition("usual")
saturday = day("2026-11-07")
sunday = day("2026-11-08")
groceries = expense("groceries")
jackets = expense("jackets")
blue = expense("blue")
red = expense("red")
price = dollars(150)
pair = dollars(300)
half = dollars(75)
zero = cents(0)
equal = {maya: price, jo: price}
settled = expect(group.everyone_is_settled(), group.suggests())


def shopping() -> Steps:
    yield usual.starts_on(saturday, weights=equal_shares(maya, jo)).recorded_by(
        maya, at=instant("2026-11-07 09:00Z")
    )
    yield maya.pays_for(groceries.id, pair, on=saturday, split=household).recorded_by(
        maya, at=instant("2026-11-07 10:00Z")
    )


def reimburse() -> Steps:
    yield expect(
        groceries.uses_definition(usual),
        groceries.has_shares(equal),
        group.suggests(transfer(jo, maya, pair)),
    )
    yield jo.pays(maya, pair, on=saturday, id="shopping").recorded_by(
        jo, at=instant("2026-11-07 18:00Z")
    )
    yield settled


def one_receipt() -> Steps:
    """The same split covers both purchases. Only Jo's jacket goes back on Sunday."""
    yield from shopping()
    yield maya.pays_for(jackets.id, pair, on=saturday, split=household).recorded_by(
        maya, at=instant("2026-11-07 12:00Z")
    )
    yield expect(
        jackets.uses_definition(usual),
        jackets.has_shares(equal),
        jackets.has_contributions({maya: pair}),
    )
    yield from reimburse()
    yield jackets.correct_charge(price).recorded_by(maya, at=instant("2026-11-08 12:00Z"))
    yield expect(
        groceries.has_shares(equal),
        jackets.has_contributions({maya: price}),
        jackets.has_shares({maya: half, jo: half}),
        group.has_payment_total(pair),
        maya.owes(half),
        jo.can_collect(half),
        group.suggests(transfer(maya, jo, half)),
    )


return_money = maya.pays(jo, price, on=sunday, id="jo-jacket").recorded_by(
    maya, at=instant("2026-11-08 14:00Z")
)
paid = expect(
    group.has_payment_count(2),
    group.has_payment_total(dollars(450)),
    group.has_payment_total(pair, sender=jo, recipient=maya),
    group.has_payment_total(price, sender=maya, recipient=jo),
)
monday = instant("2026-11-09 14:00Z")


@scenario(id="jackets.together", start=home)
def case_together() -> Steps:
    """After Maya passes on the full $150, Jo owes her $75 for the jacket Maya kept."""
    yield from one_receipt()
    yield return_money.focus_on(jo)
    yield paid
    yield expect(jo.owes(half), maya.can_collect(half), group.suggests(transfer(jo, maya, half)))


@scenario(id="jackets.apart", start=home)
def case_apart() -> Steps:
    """With individual purchases, Jo gets $150 and Maya's later return changes nothing for Jo."""
    yield from shopping()
    yield maya.pays_for(blue.id, price, on=saturday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-11-07 12:00Z")
    )
    yield maya.pays_for(red.id, price, on=saturday, split={maya: 1}).recorded_by(
        maya, at=instant("2026-11-07 12:01Z")
    )
    yield expect(blue.has_shares({jo: price}), red.has_shares({maya: price}))
    yield from reimburse()
    yield blue.correct_charge(zero).recorded_by(maya, at=instant("2026-11-08 12:00Z"))
    yield expect(
        blue.has_shares({jo: zero}),
        blue.has_contributions({maya: zero}),
        red.has_shares({maya: price}),
        red.has_contributions({maya: price}),
        groceries.has_shares(equal),
        group.has_payment_total(pair),
        jo.can_collect(price),
        maya.owes(price),
        group.suggests(transfer(maya, jo, price)),
    )
    yield return_money.focus_on(jo)
    yield paid
    yield settled
    yield red.correct_charge(zero).recorded_by(maya, at=monday)
    yield expect(red.has_shares({maya: zero}), groceries.has_shares(equal))
    yield paid
    yield settled


@scenario(id="jackets.household", start=home)
def case_household() -> Steps:
    """Taking Jo out of the named split also takes her off groceries."""
    yield from one_receipt()
    yield (
        usual.correct_to({maya: 1}).recorded_by(maya, at=instant("2026-11-08 13:00Z")).focus_on(jo)
    )
    yield expect(
        jackets.has_shares({maya: price}),
        groceries.has_shares({maya: pair}),
        jo.can_collect(pair),
        maya.owes(pair),
        group.suggests(transfer(maya, jo, pair)),
    )
    yield return_money
    yield paid
    yield expect(jo.can_collect(price), maya.owes(price), group.suggests(transfer(maya, jo, price)))


@scenario(id="jackets.match_total", start=home)
def case_match_total() -> Steps:
    """A two-to-one split restores zero balances until Maya returns her own jacket."""
    yield from one_receipt()
    yield usual.correct_to({maya: 2, jo: 1}).recorded_by(maya, at=instant("2026-11-08 13:00Z"))
    revised_food = {maya: dollars(200), jo: dollars(100)}
    yield expect(
        jackets.has_shares({maya: dollars(100), jo: dollars(50)}),
        groceries.has_shares(revised_food),
        jo.can_collect(price),
        maya.owes(price),
        group.suggests(transfer(maya, jo, price)),
    )
    yield return_money
    yield paid
    yield settled
    yield jackets.correct_charge(zero).recorded_by(maya, at=monday).focus_on(jo)
    yield paid
    yield expect(
        jackets.has_shares({maya: zero, jo: zero}),
        groceries.has_shares(revised_food),
        jo.can_collect(dollars(50)),
        maya.owes(dollars(50)),
        group.suggests(transfer(maya, jo, dollars(50))),
    )
