"""The class fee that changed can be charged to the person who booked the other class."""

from casebook import (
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
    named_split,
    payment,
    scenario,
    step,
    transfer,
)
from casebook.declaration.vocabulary import Member

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
studio = circle("Weekend classes", members=(maya, jo, leo))
pottery, prints = expense("pottery-class"), expense("print-class")
clay = named_split("pottery-students")
ink = named_split("printmaking-students")
saturday = day("2026-12-12")
monday = day("2026-12-14")


def bookings(pottery_student: Member, print_student: Member) -> Steps:
    for roster, pupil in ((clay, pottery_student), (ink, print_student)):
        yield (
            roster.definition(roster.id)
            .starts_on(saturday, weights={pupil: 1})
            .recorded_by(maya, at=instant("2026-12-12 09:00Z"))
        )
    for bill, roster in ((pottery, clay), (prints, ink)):
        yield maya.pays_for(bill.id, dollars(60), on=saturday, split=roster).recorded_by(
            maya, at=instant("2026-12-12 10:00Z")
        )
    yield expect(
        pottery.has_shares({pottery_student: dollars(60)}),
        prints.has_shares({print_student: dollars(60)}),
    )
    for pupil in (jo, leo):
        yield pupil.pays(maya, dollars(60), on=saturday, id=pupil.name).recorded_by(
            pupil, at=instant("2026-12-12 13:00Z")
        )
    yield expect(
        group.everyone_is_settled(),
        group.suggests(),
    )


correct_pottery = (
    clay.definition(clay.id)
    .correct_to(weights={jo: 1})
    .recorded_by(maya, at=instant("2026-12-14 12:00Z"))
)


@step
def correct_printmaking() -> Steps:
    yield (
        ink.definition(ink.id)
        .correct_to(weights={leo: 1})
        .recorded_by(maya, at=instant("2026-12-14 12:00Z"))
    )
    yield expect(
        payment(jo.name).has_amount(dollars(60)),
        payment(leo.name).has_amount(dollars(60)),
        pottery.has_shares({jo: dollars(80)}),
        prints.has_shares({leo: dollars(60)}),
    )


@scenario(id="classes.wrong_student_pays_extra", start=studio)
def case_wrong_student_pays() -> Steps:
    """Leo pays the $20 pottery increase and everyone looks settled a second time."""
    yield from bookings(leo, jo)
    yield pottery.correct_charge(dollars(80)).recorded_by(maya, at=instant("2026-12-14 09:00Z"))
    yield expect(
        pottery.has_shares({leo: dollars(80)}),
        group.suggests(transfer(leo, maya, dollars(20))),
    )
    yield leo.pays(maya, dollars(20), on=monday, id="surcharge").recorded_by(
        leo, at=instant("2026-12-14 10:00Z")
    )
    yield expect(group.everyone_is_settled())
    yield correct_pottery
    yield correct_printmaking().focus_on(leo)
    yield expect(
        payment("surcharge").has_amount(dollars(20)),
        group.suggests(transfer(jo, leo, dollars(20))),
        leo.can_collect(dollars(20)),
    )


@scenario(id="classes.inspect_before_sending", start=studio)
def case_check_before_sending() -> Steps:
    """Fixing both roster entries before sending the extra $20 keeps Leo out of the transfer."""
    yield from bookings(leo, jo)
    yield pottery.correct_charge(dollars(80)).recorded_by(maya, at=instant("2026-12-14 09:00Z"))
    yield expect(group.suggests(transfer(leo, maya, dollars(20))))
    yield correct_pottery
    yield correct_printmaking().focus_on(leo)
    yield expect(
        group.suggests(transfer(jo, maya, dollars(20))),
        leo.is_settled(),
    )


@scenario(id="classes.correct_rosters", start=studio)
def case_correct_rosters() -> Steps:
    """A correctly entered class roster charges Jo the whole increase."""
    yield from bookings(jo, leo)
    yield pottery.correct_charge(dollars(80)).recorded_by(maya, at=instant("2026-12-14 09:00Z"))
    yield expect(
        group.suggests(transfer(jo, maya, dollars(20))),
        leo.is_settled(),
    )


@scenario(id="classes.one_cent_difference", start=studio)
def case_penny() -> Steps:
    """A one-cent pottery price difference charges Leo the penny."""
    yield from bookings(leo, jo)
    yield pottery.correct_charge(cents(6001)).recorded_by(maya, at=instant("2026-12-14 09:00Z"))
    yield expect(
        group.suggests(transfer(leo, maya, cents(1))),
        pottery.has_shares({leo: cents(6001)}),
    )
