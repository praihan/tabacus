"""Assemble recorded Casebook results into one self-contained HTML walkthrough."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from typing import assert_never

import htpy as h
from markupsafe import Markup

from casebook.results import RunResult

from ._changes import affected_member
from ._chapters import Page, pages
from ._formatting import Names
from ._presentation import Case, Interpretation, Narrative
from ._timeline import Stop, Timeline, timelines
from .components.chapters import reader
from .components.checks import inspector
from .components.common import plain, token
from .components.history import history
from .components.ledger import ledger
from .components.summary import summaries
lazy from ..research import FailedCases, ReviewCases, Verification

ASSETS = Path(__file__).with_name("assets")
MAX_BYTES = 1_000_000  # Visualize's inline fragment limit.


def _case_menu(cases: tuple[Case, ...]) -> tuple[list[h.Element], str]:
    """Build bookmark keys and preserve the default source of older walkthroughs."""
    counts = Counter(case.run.story_id for case in cases)
    occurrences: Counter[tuple[str, str]] = Counter()
    has_duplicate_ids = len(counts) < len(cases)
    source_ids = []
    options = []
    for index, case in enumerate(cases):
        story = plain(case.run.story_id)
        label = plain(case.label or case.run.title)
        occurrences[story, label] += 1
        qualified = json.dumps((story, label, occurrences[story, label]))
        # Older menus qualified every ID if any story was repeated. Accept both
        # spellings, but keep a unique story's own key stable as its peers change.
        source_ids.append(qualified if has_duplicate_ids else story)
        key, alias = (qualified, story) if counts[story] > 1 else (story, qualified)
        options.append(h.option(value=index, data_key=key, data_alias=alias)[label])
    source = source_ids[0] if len(cases) == 1 else json.dumps(source_ids)
    return options, source


def _circle(
    timeline: Timeline, stops: list[Stop], story: list[Page], comparison: h.Element | None
) -> h.Element:
    run = timeline.case.run
    name = Names(stops[0].state)
    focus = timeline.focus
    if focus and focus.stop.group == stops[0].group:
        start, member = focus.stop, focus.member
    else:
        start = stops[-1]
        member = affected_member(start.before, start.state)
    return h.template(
        data_group=plain(start.group) if start.group is not None else None,
        data_name=plain(start.state.name),
        data_end=stops[-1].position,
        data_focus=start.position if focus and focus.stop is start else None,
        data_position=start.position,
        data_member=token(member),
        data_section="expenses" if stops[-1].state.expenses else "payments",
    )[
        summaries(timeline, stops, name, story, comparison),
        h.div(".body")[
            history(stops, focus.stop if focus else None, name),
            ledger(stops, name),
        ],
        inspector(run, stops, name),
    ]


def _replay(
    timeline: Timeline,
    cases: tuple[Case, ...],
    indices: dict[int, int],
    story: list[Page],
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

    notice = None
    initial = 0
    groups = list(timeline.circles)
    if not run.passed:
        failure = run.steps[-1].location
        initial = groups.index(failure.group_key)
        circle = run.final[failure.group_key].name
        notice = h.div("#notice.reject", role="alert")[
            f"Replay stopped in {circle} at {failure.phase} step {failure.number}. "
            "See the failed check in the debug toolbox."
        ]
    elif timeline.focus:
        initial = groups.index(timeline.focus.stop.group)

    return h.template(
        data_replay=indices[id(run)],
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
        notice,
        [_circle(timeline, stops, story, comparison) for stops in timeline.circles.values()],
    ]


def render(
    *stories: RunResult | Case,
    source: str | None = None,
    title: str | None = None,
    narrative: Narrative | None = None,
) -> str:
    """Return a self-contained HTML fragment in the supplied case order.

    Pass runs directly to preserve their focus. Use Case to add a label,
    temporary focus, interpretation or comparison. Each run can appear once.
    Runs from different findings may share local story IDs. Optional chapters
    refer to those exact runs. Failed runs bypass the chapter reader.

    >>> from tabacus_tools import replay
    >>> runs = replay.run_scenarios("payments.partial_rent")
    >>> html = render(*runs)

    The source identifies the walkthrough when restoring a saved selection.
    It defaults to the ordered case IDs. Give runs with the same local ID
    distinct labels to keep their bookmarks stable under a shared source.
    The viewer reserves the finding/ prefix for named finding walkthroughs.
    A fragment over the host's 1,000,000-byte UTF-8 limit raises ValueError.
    """
    if source is not None and not source.strip():
        raise ValueError("Supply a nonempty source or omit it to use the story IDs.")
    if title is not None and not title.strip():
        raise ValueError("Supply a nonempty title or omit it to use the story title.")

    selected = timelines(stories)
    cases = tuple(timeline.case for timeline in selected.values())
    indices = {identity: i for i, identity in enumerate(selected)}
    options, default_source = _case_menu(cases)
    source = source or default_source
    brand = (
        f"Casebook / {source.removeprefix('finding/')}"
        if source.startswith("finding/")
        else "Casebook"
    )
    story = []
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
            [_replay(t, cases, indices, story, title) for t in selected.values()],
            h.div("#replay"),
        ],
    ]
    return _document(content, source, guided=chapters is not None)


def render_finding(
    checked: Verification,
    *,
    example_note: Interpretation | None = None,
    control_note: Interpretation | None = None,
    narrative: Narrative | None = None,
) -> str:
    """Present a verified finding without rerunning its stories.

    Use example_note and control_note to explain the selected runs. Both
    notes are optional. The viewer always labels and links a pair both ways.
    A single example has no comparison link. The finding name identifies
    the walkthrough across revisions, including while work is in progress.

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
    checked: Verification, example_note: Interpretation | None, control_note: Interpretation | None
) -> list[Case]:
    """Select the verified examples, or just the failed executions."""
    selected = checked.for_review()
    match selected:
        case FailedCases(runs):
            return [Case(run) for run in runs]
        case ReviewCases(example, control):
            if control is None and control_note is not None:
                raise ValueError(f"Finding {checked.finding.name} has no control.")
            cases = [
                Case(example, label="Example", interpretation=example_note, compare_to=control)
            ]
            if control is not None:
                cases.append(
                    Case(control, label="Control", interpretation=control_note, compare_to=example)
                )
            return cases
        case _:
            assert_never(selected)


def _asset(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8").rstrip()


def _document(content: h.Fragment, source: str, *, guided: bool) -> str:
    """Version the escaped content independently of the bundled styles and scripts."""
    styles = _asset("viewer.css")
    if guided:
        styles += "\n" + _asset("chapters.css")
    # Only repository assets bypass htpy's escaping.
    markup = content.__html__()
    version = sha256(source.encode() + b"\0" + markup.encode()).hexdigest()
    scripts = "\n\n".join(_asset(name) for name in ("navigation.js", "bookmarks.js", "viewer.js"))
    fragment = h.div(
        "#tabacus-replay",
        role="region",
        aria_label="Tabacus group replay",
        data_version=version,
        data_source=plain(source),
    )[
        h.style[Markup(styles)],
        markup,
        h.script[Markup(f'(() => {{\n"use strict";\n{scripts}\n}})();')],
    ]
    html = str(fragment.__html__())
    if len(html.encode("utf-8")) > MAX_BYTES:
        raise ValueError(
            "Replay exceeds the inline limit of 1,000,000 bytes. "
            "Select fewer stories or a shorter run."
        )
    return html
