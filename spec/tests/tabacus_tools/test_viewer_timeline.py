"""The viewer resolves the original execution, including steps with no committed edit."""

from dataclasses import replace
from unittest.mock import patch

import pytest

from casebook import (
    Fixture,
    Steps,
    cents,
    circle,
    day,
    expect,
    group,
    instant,
    member,
    named_split,
    scenario,
)
from casebook.execution import run
from casebook.reporting import Names
from casebook.results import Accepted, RunResult
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from tabacus_tools import viewer
from tabacus_tools.viewer._changes import changed_suggestions, member_account, share_changes
from tabacus_tools.viewer._formatting import day_label, event_title, money, recorded_at
from tabacus_tools.viewer._timeline import Timeline
from tabacus_tools.viewer.components.splits import splits

from .helpers import FixedSnapshot
from .viewer_samples import NOON, SATURDAY, payments


def test_interleaved_steps_attach_to_their_own_circle() -> None:
    result = run(case_two_receipts_named_paint)
    timeline = Timeline(viewer.Case(result))
    home, studio = timeline.circles["home"], timeline.circles["studio"]
    assert [s.position for s in home] == [0, 1, 2]
    assert [s.position for s in studio] == [0, 1]
    assert home[1].attempt is result.steps[0] and home[2].attempt is result.steps[2]
    assert studio[1].attempt is result.steps[1]
    assert home[2].state is result.final["home"]
    assert timeline.failure is None
    person = next(iter(home[2].state.balances))
    copied = member("Wrong Circle", id=person.id)
    dest = timeline.resolve(viewer.Focus(result.attempts[2], member=copied))
    assert dest.stop is home[2] and dest.member is person

    unrelated = run(case_two_receipts_named_paint)
    with pytest.raises(ValueError, match="this execution"):
        timeline.resolve(viewer.Focus(unrelated.attempts[2], member=person))


def test_starting_check_and_repeated_trials_preserve_the_ledger() -> None:
    a, b = member("A", id=1), member("B", id=2)
    club = circle("Club", members=(a, b))
    trial = a.pays(a, cents(1), on=SATURDAY, id="self").recorded_by(b, at=NOON)
    rejected = trial.expect_rejection(because="A payment needs two distinct members.")
    accepted = a.pays(b, cents(1), on=SATURDAY, id="real").recorded_by(b, at=NOON)

    @scenario(id="test.trials", start=club)
    def story() -> Steps:
        """Two expected rejections and an unexpectedly accepted trial."""
        yield expect(group.everyone_is_settled())
        yield rejected
        yield rejected
        yield accepted.expect_rejection(because="Expected to fail.")

    result = run(story)
    assert not result.passed and isinstance(result.attempts[-1].observation, Accepted)
    timeline = Timeline(viewer.Case(result))
    stops = timeline.circles[None]
    assert len(stops) == 4
    assert timeline.failure is result.attempts[-1]
    for stop in stops:
        assert stop.state is result.initial[None]
        assert member_account(stop.before, a) == member_account(stop.state, a)
        assert not changed_suggestions(stop.before.suggestions, stop.state.suggestions)
        assert not list(share_changes(stop)) and not stop.state.payments
    for i, attempt in enumerate(result.attempts, 1):
        assert timeline.resolve(viewer.Focus(attempt, member=b)).stop is stops[i]
        assert "tried" in event_title(stops[i], Names(stops[i].state))

    bad = replace(result.attempts[-1], _after=FixedSnapshot(replace(result.final[None])))
    with pytest.raises(ValueError, match="cannot commit"):
        viewer.render(replace(result, steps=(*result.steps[:-1], bad)))


def test_failed_setup_and_failed_initial_check_have_different_stops() -> None:
    a = member("A", id=1)
    start = circle("Club", members=(a,))
    invalid = a.pays(a, cents(1), on=SATURDAY, id="bad").recorded_by(a, at=NOON)
    setup = Fixture(id="fixture.bad", title="Invalid payment", start=start, steps=(invalid,))

    @scenario(id="test.failed", start=setup)
    def story() -> Steps:
        """The payment is absent."""
        yield expect(group.has_payment_count(1))

    for initial, position in ((setup, 1), (start, 0)):
        result = run(replace(story, start=initial))
        assert not result.passed
        timeline = Timeline(viewer.Case(result))
        stop = timeline.circles[None][-1]
        assert stop.position == position and timeline.failure is result.steps[-1]
        assert stop.state is result.initial[None] and timeline.focus is None


def test_equal_snapshot_from_another_execution_breaks_continuity() -> None:
    result, other = payments(2), payments(2)
    with pytest.raises(ValueError, match="does not follow"):
        viewer.render(replace(result, steps=(result.steps[0], *other.steps[1:])))
    # Even a final ledger with identical amounts must come from the selected execution.
    with (
        patch.object(RunResult, "final", other.final),
        pytest.raises(ValueError, match="final ledger"),
    ):
        viewer.render(result)


def test_exact_labels_and_utc_times() -> None:
    one, two = member("Alex", id=2**53), member("Alex", id=2**53 + 1)
    state = replace(payments(1).initial[None], balances=frozendict({one: cents(0), two: cents(0)}))
    names = Names(state)
    assert names(member("Other", id=one.id)) == f"Alex (ID {one.id})"
    assert names(two) == f"Alex (ID {two.id})"
    assert names(member("Outsider", id=3)) == "Outsider"
    assert money(2**53 - 1) == "$90,071,992,547,409.91"
    assert money(2**53 - 2) == "$90,071,992,547,409.90"
    assert money(-1) == "-$0.01" and money(0, fixed=True) == "$0.00"
    assert day_label(day("2026-01-01")) == "Jan 1, 2026"
    assert recorded_at(instant("2026-01-01 01:15+02:00")) == "Dec 31, 2025 · 23:15 UTC"


def test_split_headlines_distinguish_years_and_exact_weights() -> None:
    a, b = member("A", id=1), member("B", id=2)
    fees = named_split("fees")
    first, second = fees.definition("first"), fees.definition("second")

    @scenario(id="test.weights", start=circle("Club", members=(a, b)))
    def story() -> Steps:
        """January agreements a year apart."""
        yield first.starts_on(day("2025-01-01"), weights={a: 1, b: 1}).recorded_by(a, at=NOON)
        yield second.starts_on(day("2026-01-01"), weights={a: 1, b: 1}).recorded_by(a, at=NOON)
        yield first.correct(weights={a: 2**53, b: 2**53 + 1}).recorded_by(a, at=NOON)
        yield expect(group.everyone_is_settled())

    result = run(story)
    assert result.passed
    stops = Timeline(viewer.Case(result)).circles[None]
    labels = [event_title(stop, Names(stop.state)) for stop in stops]
    assert "Jan 1, 2025" in labels[1] and "Jan 1, 2026" in labels[2]
    assert "Jan 1, 2025" in labels[3] and "equal shares" not in labels[3]
    original, corrected, later = [str(row) for row in splits(stops, Names(stops[0].state))]
    assert 'data-until="3"' in original and 'data-from="3"' in corrected
    assert "Jan 1, 2025" in corrected and "Jan 1, 2026" in later
    assert "A 50%" in corrected and "B 50%" in corrected
    assert str(2**53) in corrected and str(2**53 + 1) in corrected
