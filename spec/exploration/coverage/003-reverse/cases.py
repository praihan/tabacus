"""A member can follow the settlement suggestions in reverse order."""

from casebook import Steps, circle, day, dollars, expect, group, instant, member, scenario, transfer

jo, maya, leo = member("Jo", id=1), member("Maya", id=2), member("Leo", id=3)
home = circle("Home", members=(jo, maya, leo))


@scenario(id="settlement.second_recipient_first", start=home)
def case_second_recipient_first() -> Steps:
    """Jo pays Leo first and Maya's suggested payment stays at $30."""
    saturday = day("2026-10-10")
    yield maya.pays_for("supplies", dollars(30), on=saturday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-10-10 10:00Z")
    )
    yield leo.pays_for("groceries", dollars(20), on=saturday, split={jo: 1}).recorded_by(
        leo, at=instant("2026-10-10 11:00Z")
    )
    yield expect(group).suggests(transfer(jo, maya, dollars(30)), transfer(jo, leo, dollars(20)))
    yield jo.pays(leo, dollars(20), on=saturday, id="groceries-paid").recorded_by(
        jo, at=instant("2026-10-10 12:00Z")
    )
    yield expect(leo).is_settled()
    yield expect(group).suggests(transfer(jo, maya, dollars(30)))
    yield jo.pays(maya, dollars(30), on=saturday, id="supplies-paid").recorded_by(
        jo, at=instant("2026-10-10 13:00Z")
    )
    yield expect(group).everyone_is_settled()
