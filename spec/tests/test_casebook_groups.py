"""Fixture isolation and authoring errors in stories with named groups."""

import pytest

from scenarios.casebook import Steps, cents, dollars, expect, group, in_group, scenario
from scenarios.casebook.declaration.steps import CircleStep
from scenarios.casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo, maya

from .home_and_studio import home, home_utilities_due, studio_supplies_due

pay_utilities = jo.pays(maya, dollars(40), on="2026-09-12", id="utilities").recorded_by(
    jo, at="2026-09-12T12:00:00Z"
)


def test_reusing_a_fixture_resolves_it_independently_per_key_and_per_run() -> None:
    starts = {"left": home_utilities_due, "right": home_utilities_due}

    @scenario(id="test.shared_start", start=starts)
    def pay_on_left() -> Steps:
        """A payment on the left leaves the right ledger untouched."""
        left = in_group("left")
        yield left(expect(jo).owes(dollars(40)))
        yield left(pay_utilities)
        yield in_group("right")(expect(jo).owes(dollars(40)))

    starts.clear()
    first, second = run(pay_on_left), run(pay_on_left)
    assert first == second
    assert first.passed
    assert first.final["left"].balances == {maya: cents(0), jo: cents(0)}
    assert first.final["right"] == run(home_utilities_due).final[None]
    assert [s.location.group_key for s in first.steps if s.location.phase == "fixture"] == [
        "left",
        "left",
        "right",
        "right",
    ]


@pytest.mark.parametrize("step", [pay_utilities, expect(jo).is_settled()], ids=["action", "check"])
@pytest.mark.parametrize("key", [None, "Home"], ids=["unscoped", "unknown_key"])
def test_invalid_group_reference_reports_scenario_and_step(
    key: str | None, step: CircleStep
) -> None:
    @scenario(
        id="test.invalid_scope", start={"home": home_utilities_due, "studio": studio_supplies_due}
    )
    def invalid_scope() -> Steps:
        """Only declared keys can select a ledger."""
        yield in_group("home")(expect(jo).owes(dollars(40)))
        yield step if key is None else in_group(key)(step)
        pytest.fail("The runner resumed the story after an invalid group reference.")

    message = "Choose a group with in_group" if key is None else "Unknown group key 'Home'"
    with pytest.raises(
        TypeError if key is None else ValueError,
        match=rf"(?s){message}.*test\.invalid_scope, step 2",
    ):
        run(invalid_scope)


def test_group_key_requires_a_mapped_start() -> None:
    @scenario(id="test.single_start", start=home_utilities_due)
    def unexpected_key() -> Steps:
        """A bare starting fixture has no group keys."""
        yield in_group("home")(expect(group).has_edit_count(2))

    with pytest.raises(TypeError, match=r"(?s)Group key 'home'.*test\.single_start, step 1"):
        run(unexpected_key)


@pytest.mark.parametrize("subject", [home, "jo"], ids=["fixed_circle", "stray_string"])
def test_expect_rejects_unsupported_subjects(subject: object) -> None:
    with pytest.raises(TypeError, match=rf"expect\(\) received {type(subject).__name__}\."):
        expect(subject)  # ty: ignore[no-matching-overload]
