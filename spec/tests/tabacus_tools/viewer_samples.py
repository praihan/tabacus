"""Measure complete fragments with python -m tests.tabacus_tools.viewer_samples from spec/."""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    equal_weights,
    expect,
    group,
    instant,
    member,
    named_split,
    scenario,
)
from casebook.execution import run
from casebook.results import RunResult
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from tabacus_tools import viewer
from tabacus_tools.viewer.examples import rent
from tabacus_tools.viewer.examples.expenses import TITLE as EXPENSE_TITLE
from tabacus_tools.viewer.examples.expenses import expense_story
from tabacus_tools.viewer.examples.settlement import TITLE, settlement_story

SATURDAY = day("2026-11-07")
NOON = instant("2026-11-07 12:00Z")


def forgiven_payment(note: str) -> RunResult:
    """Jo records a payment and the amount Maya forgave."""

    @scenario(id="test.forgiveness", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """Show the member's note separately from the story commentary."""
        yield maya.pays_for("lunch", cents(450), on=SATURDAY, split={jo: 1}).recorded_by(
            maya, at=NOON
        )
        yield jo.pays(maya, cents(400), on=SATURDAY, id="cash").recorded_by(jo, at=NOON)
        yield (
            maya.forgives(jo, cents(50), on=SATURDAY, id="rest", note=note)
            .recorded_by(jo, at=NOON)
            .focus_on(jo, commentary="Jo recorded both entries.")
        )

    result = run(story)
    assert result.passed
    return result


def payments(count: int = 78) -> RunResult:
    """Record tied one-cent payments with IDs in reverse numeric order."""
    ana, bo = member("Ana", id=1), member("Bo", id=2)

    @scenario(id="test.payments", start=circle("Club", members=(ana, bo)))
    def story() -> Steps:
        """Payments"""
        for number in range(count, 0, -1):
            yield ana.pays(bo, cents(1), on=SATURDAY, id=str(number)).recorded_by(bo, at=NOON)
        yield expect(group.has_payment_count(count))

    result = run(story)
    assert result.passed
    return result


def bills(count: int = 39) -> RunResult:
    """Add equal one-off expenses in recording order with no later corrections."""
    ana, bo = member("Ana", id=1), member("Bo", id=2)

    @scenario(id="test.bills", start=circle("Club", members=(ana, bo)))
    def story() -> Steps:
        """Bills"""
        for i in range(1, count + 1):
            yield ana.pays_for(
                f"bill-{i}", cents(100), on=SATURDAY, split=equal_weights(ana, bo)
            ).recorded_by(ana, at=NOON)
        yield expect(bo.owes(cents(count * 50)))

    result = run(story)
    assert result.passed
    return result


def shared_bills(*, members: int, bills: int, corrections: int) -> RunResult:
    """Change every account with each bill, then revise all the bills together."""
    people = tuple(member(f"Person {i}", id=i) for i in range(1, members + 1))
    payer, second, *_ = people
    split = named_split("fees")
    terms = split.definition("winter")
    weights = dict.fromkeys(people, 1)

    @scenario(id="test.revisions", start=circle("Club", members=people))
    def story() -> Steps:
        """Membership fees revised after all expenses."""
        yield terms.starts_on(SATURDAY, weights=weights).recorded_by(payer, at=NOON)
        for i in range(bills):
            yield payer.pays_for(f"bill-{i}", cents(8400), on=SATURDAY, split=split).recorded_by(
                payer, at=NOON
            )
        for i in range(corrections):
            yield terms.correct(weights=weights | {second: i + 2}).recorded_by(payer, at=NOON)
        yield expect(group.has_payment_count(0))

    result = run(story)
    assert result.passed and len(result.attempts) == 1 + bills + corrections
    return result


def fees(shared: int) -> RunResult:
    """Exercise a correction that affects five or six bills across seven perspectives."""
    people = tuple(member(name, id=i) for i, name in enumerate("ABCDEFG", 1))
    a, b, *_ = people
    split = named_split("fees")
    terms = split.definition("winter")
    weights = dict.fromkeys(people, 1)

    @scenario(id=f"test.fees{shared}", start=circle("Club", members=people))
    def story() -> Steps:
        """Fees"""
        yield terms.starts_on(SATURDAY, weights=weights).recorded_by(a, at=NOON)
        for i in range(1, 7):
            agreement = split if i <= shared else weights
            yield a.pays_for(f"fee-{i}", cents(700), on=SATURDAY, split=agreement).recorded_by(
                a, at=NOON
            )
        for person in people[1:]:
            yield person.pays(a, cents(600), on=SATURDAY, id=person.name).recorded_by(a, at=NOON)
        yield expect(group.everyone_is_settled())
        yield terms.correct(weights=weights | {b: 2}).recorded_by(a, at=NOON).focus_on(b)
        yield expect(group.has_payment_count(6))

    result = run(story)
    assert result.passed and len(result.attempts) == 14
    return result


def fragments() -> dict[str, str]:
    """Render representative direct, guided and high-volume walkthroughs."""
    cases, story = settlement_story()
    six, five = fees(6), fees(5)
    long_run = payments()
    expenses = bills()
    utilities = expense_story()
    rent_cases = rent.rent_cases()
    paint = run(case_two_receipts_named_paint)
    comparison = viewer.Narrative(
        chapters=(
            viewer.Chapter(six, title="Six", narration="Six", visual="members"),
            viewer.Chapter(
                five, title="Five", narration="Five", visual="members", kind="comparison"
            ),
        ),
    )
    samples = {
        "Rent": viewer.render(*rent_cases, source=rent.SOURCE, title=rent.TITLE),
        "Two Circles": viewer.render(paint),
        "Settlement": viewer.render(*cases, title=TITLE, narrative=story),
        "Fees": viewer.render(six, five, narrative=comparison),
        "Payments": viewer.render(long_run),
        "Bills": viewer.render(expenses, title="Bills"),
        "Utilities": viewer.render(utilities, title=EXPENSE_TITLE),
    }
    for members, count, corrections in [(12, 40, 0), (7, 20, 10), (20, 30, 1)]:
        result = shared_bills(members=members, bills=count, corrections=corrections)
        edits = "1 correction" if corrections == 1 else f"{corrections} corrections"
        label = f"{members} members, {count} bills, {edits}"
        samples[label] = viewer.render(result)
    return samples


def report(label: str, fragment: str) -> None:
    """Count UTF-8 bytes, including the surrounding tags in the markup column."""
    size = len(fragment.encode())
    css = len(fragment.partition("<style>")[2].partition("</style>")[0].encode())
    js = len(fragment.partition("<script>")[2].partition("</script>")[0].encode())
    print(f"{label:44} {size - css - js:9,} {css:9,} {js:9,} {size:9,}")


if __name__ == "__main__":
    print(f"{'Walkthrough':44} {'Markup':>9} {'Styles':>9} {'Script':>9} {'Total':>9}")
    for label, fragment in fragments().items():
        report(label, fragment)
