"""Assemble recorded Casebook results into one self-contained HTML walkthrough."""

from pathlib import Path
from typing import assert_never

import htpy as h
from markupsafe import Markup

from casebook.reporting import Names, failure_details
from casebook.results import RunResult, StepResult

from ._chapters import pages
from ._presentation import Case, Narrative
from ._timeline import Stop, Timeline, timelines
from .components.chapters import reader
from .components.common import plain, token
from .components.history import history
from .components.ledger import ledger
from .components.summary import summaries
lazy from ..research import FailedCases, ReviewCases, Verification

ASSETS = Path(__file__).with_name("assets")
MAX_BYTES = 1_000_000  # Visualize's inline fragment limit.


def _failure(step: StepResult, stop: Stop) -> h.Element:
    subject, expected, observed = failure_details(step)
    loc = step.location
    source = "Setup" if loc.phase == "fixture" else "Scenario"
    return h.section(".failure", role="alert", data_at=stop.position)[
        h.div(".caps.reject")["Failed expectation"],
        h.h2[plain(subject)],
        h.p[h.strong["Expected · "], plain(expected)],
        h.p[h.strong["Observed · "], plain(observed)],
        h.p(".muted")[
            f"{stop.state.name} · Event {stop.position} · {source} · {loc.story_id} · step {loc.number}"
        ],
    ]


def _circle(timeline: Timeline, stops: list[Stop], comparison: h.Element | None) -> h.Element:
    failure = timeline.failure
    if failure and failure.location.group_key != stops[0].group:
        failure = None
    name = Names(stops[0].state)
    focus = timeline.focus
    if focus and focus.stop.group == stops[0].group:
        start, member = focus.stop, focus.member
    else:
        start = stops[-1]
        member = None
    return h.template(
        data_group=plain(start.group) if start.group is not None else None,
        data_name=plain(start.state.name),
        data_end=stops[-1].position,
        data_focus=start.position if focus and focus.stop is start else None,
        data_position=start.position,
        data_member=token(member),
        data_section="expenses" if stops[-1].state.expenses else "payments",
    )[
        _failure(failure, stops[-1]) if failure else None,
        summaries(timeline, stops, name, comparison),
        h.div(".body")[
            history(stops, focus.stop if focus else None, name, failed=failure is not None),
            ledger(stops, name),
        ],
    ]


def _replay(
    timeline: Timeline,
    cases: tuple[Case, ...],
    indices: dict[int, int],
    title: str | None,
) -> h.Element:
    case = timeline.case
    run = case.run
    comparison = None
    if timeline.focus and case.compare_to:
        target = indices[id(case.compare_to)]
        other = cases[target]
        comparison = h.button("#compare", type="button", data_target=target)[
            f"Compare with “{other.label or other.run.title}” →"
        ]

    initial = 0
    groups = list(timeline.circles)
    if timeline.failure:
        initial = groups.index(timeline.failure.location.group_key)
    elif timeline.focus:
        initial = groups.index(timeline.focus.stop.group)

    return h.template(
        data_replay=True,
        data_circle=initial,
        data_failed=not run.passed,
        data_title=plain(title or run.title),
    )[
        h.label("#circle-field.case-field.together", hidden=len(groups) == 1)[
            "Circle",
            h.select("#circle")[
                [
                    h.option(value=i)[
                        f"{run.initial[key].name} · {key}"
                        if key is not None
                        else plain(run.initial[key].name)
                    ]
                    for i, key in enumerate(groups)
                ]
            ],
        ],
        [_circle(timeline, stops, comparison) for stops in timeline.circles.values()],
    ]


def render(
    *stories: RunResult | Case,
    source: str | None = None,
    title: str | None = None,
    narrative: Narrative | None = None,
) -> str:
    """Return a self-contained HTML fragment in the supplied case order.

    Pass runs directly to preserve their focus. Use Case to add a label,
    temporary focus, note or comparison. Each run can appear once.
    Runs from different findings may share local story IDs. Optional chapters
    refer to those exact runs. Failed runs bypass the chapter reader.

    >>> from tabacus_tools import replay
    >>> runs = replay.run_scenarios("payments.partial_rent")
    >>> html = render(*runs)

    Optional source identifies the walkthrough for follow-up questions.
    Use finding/ for the name shown in a finding walkthrough. Selection is
    local to the open viewer. Unmarked runs open on the group at the end.
    A fragment over the host's 1,000,000-byte UTF-8 limit raises ValueError.
    """
    if source is not None and not source.strip():
        raise ValueError("Supply a nonempty source or omit it.")
    if title is not None and not title.strip():
        raise ValueError("Supply a nonempty title or omit it to use the story title.")

    selected = timelines(stories)
    cases = tuple(timeline.case for timeline in selected.values())
    indices = {identity: i for i, identity in enumerate(selected)}
    options = [
        h.option(value=i, data_story=plain(case.run.story_id))[plain(case.label or case.run.title)]
        for i, case in enumerate(cases)
    ]
    brand = (
        f"Casebook / {source.removeprefix('finding/')}"
        if source and source.startswith("finding/")
        else "Casebook"
    )
    chapters = None
    if narrative and all(case.run.passed for case in cases):
        story = pages(narrative, selected)
        chapters = reader(narrative.headline or title or cases[0].run.title, brand, story, indices)
    content = h.fragment[
        chapters,
        h.div(".shell", hidden=True)[
            h.header(".top.across")[
                h.div[h.div(".caps.brand")[brand], h.h1("#title")],
                h.label(".case-field.together", hidden=len(cases) == 1)[
                    "Case",
                    h.select("#variation")[options],
                ],
                h.label("#circle-field", hidden=True),
            ],
            [_replay(t, cases, indices, title) for t in selected.values()],
            h.div("#replay"),
        ],
    ]
    return _document(content, source, guided=chapters is not None)


def render_finding(
    checked: Verification,
    *,
    example_note: str | None = None,
    control_note: str | None = None,
    narrative: Narrative | None = None,
) -> str:
    """Present a verified finding without rerunning its stories.

    Use example_note and control_note to explain the selected runs. Both
    notes are optional. The viewer always labels and links a pair both ways.
    A single example has no comparison link. The finding name identifies
    the walkthrough to Codex for follow-up questions.

    Blockers raise ValueError. Reproducible failures appear on their own
    without interpretations or chapters. Use checked.for_review().runs
    for any narrative destinations.
    """
    item = checked.finding
    return render(
        *_finding_cases(checked, example_note, control_note),
        source=f"finding/{item.name}",
        title=item.title,
        narrative=narrative,
    )


def _finding_cases(
    checked: Verification, example_note: str | None, control_note: str | None
) -> list[Case]:
    """Select the verified examples, or just the failed executions."""
    selected = checked.for_review()
    match selected:
        case FailedCases(runs):
            return [Case(run) for run in runs]
        case ReviewCases(example, control):
            if control is None and control_note is not None:
                raise ValueError(f"Finding {checked.finding.name} has no control.")
            cases = [Case(example, label="Example", note=example_note, compare_to=control)]
            if control is not None:
                cases.append(Case(control, label="Control", note=control_note, compare_to=example))
            return cases
        case _:
            assert_never(selected)


def _asset(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8").rstrip()


def _document(content: h.Fragment, source: str | None, *, guided: bool) -> str:
    """Bundle the reader and replay in one self-contained fragment."""
    styles = _asset("viewer.css")
    if guided:
        styles += "\n" + _asset("chapters.css")
    # Only repository assets bypass htpy's escaping.
    scripts = "\n\n".join(_asset(name) for name in ("navigation.js", "evidence.js", "viewer.js"))
    fragment = h.div(
        "#tabacus-replay",
        role="region",
        aria_label="Tabacus group replay",
        data_source=plain(source) if source else None,
    )[
        h.style[Markup(styles)],
        content,
        h.script[Markup(f'(() => {{\n"use strict";\n{scripts}\n}})();')],
    ]
    html = str(fragment.__html__())
    if len(html.encode("utf-8")) > MAX_BYTES:
        raise ValueError(
            "Replay exceeds the inline limit of 1,000,000 bytes. "
            "Select fewer stories or a shorter run."
        )
    return html
