"""Event explanations stay attached to their subject as the reader explores accounts."""

import htpy as h

from casebook.results import AttemptResult, Rejected

from .._changes import MemberAccount, MemberChange, member_change
from .._chapters import Page, SummarySubject, summary_subjects
from .._formatting import Names, balance_label, event_title, money, unchanged_reason
from .._presentation import Interpretation
from .._timeline import Stop, Timeline
from .common import instructions, plain, suggested_routes
from .members import account_comparison


def _card(account: MemberAccount, name: Names, heading: str, show_plan: bool) -> h.Element:
    plan = instructions(account, name)
    return h.div(class_="state" if heading == "Before" else "state after")[
        h.h3[heading, " · ", name(account.member)],
        None if show_plan else h.div(".person")[balance_label(account.balance.cents)],
        [h.div(".person.instruction" if show_plan else ".money")[line] for line in plan],
    ]


def _describe(stop: Stop, change: MemberChange | None, name: Names) -> tuple[str, str]:
    """Choose a headline and detail without deciding which evidence to show."""
    if not stop.attempt:
        return "Starting balances", "No entries have been recorded in this Circle."
    if stop.before is stop.state:
        return _uncommitted(stop.attempt)

    title = event_title(stop, name)
    if change is None:
        return title, ""

    who = name(change.member)
    # Only a change of payer or recipient at the same balance outranks a corrected share.
    plan_change = None if change.balance_changed else change.plan_change
    if change.changed_bills and plan_change != "routes":
        return _changed_shares(change, title, who)
    if plan_change:
        return _changed_instructions(change, title, who)
    if change.balance_changed and stop.everyone_settled:
        return "Everyone is settled.", f"{title}. No further payments are suggested."
    return _ordinary_event(change, title, who)


def _uncommitted(attempt: AttemptResult) -> tuple[str, str]:
    status = "Edit rejected" if isinstance(attempt.observation, Rejected) else "Trial only"
    return f"{status}. The ledger is unchanged.", unchanged_reason(attempt)


def _changed_instructions(change: MemberChange, title: str, who: str) -> tuple[str, str]:
    if change.routes_changed:
        role = "recipient" if change.after.balance.cents < 0 else "payer"
        return f"{who}’s suggested {role} changed.", f"{title}. {who} still {_status(change)}."
    return f"{who}’s suggested amounts changed.", f"{title}. {who} {_status(change)}."


def _changed_shares(change: MemberChange, title: str, who: str) -> tuple[str, str]:
    n = len(change.changed_bills)
    count = "one bill" if n == 1 else f"{n} bills"
    detail = f"{title}. {who} {_status(change)}."
    sent = change.after.sent
    if sent and sent == change.before.sent and not change.stop.commentary:
        detail += f" The {money(sent)} already sent still counts."
    return f"{who}’s share changed on {count}.", detail


def _ordinary_event(change: MemberChange, title: str, who: str) -> tuple[str, str]:
    status = _status(change)
    if not change.balance_changed:
        detail = (
            f"{who} {status}, the same as before."
            if change.after.balance.cents
            else f"{who} is still settled."
        )
        return f"{title}.", detail

    detail = f"{title}."
    if change.new_share is not None:
        detail += f" {who}’s share is {money(change.new_share.cents)}."
    return f"{who} {status}.", detail


def _status(change: MemberChange) -> str:
    now = change.after.balance.cents
    return balance_label(now).lower() if now else "is settled"


def _evidence(change: MemberChange, name: Names) -> h.Element:
    table = None
    if change.changed_bills:
        table = account_comparison(change, name, changed_only=True)
        if not change.routes_changed:
            return table

    cards = h.div(".duo")[
        _card(change.before, name, "Before", change.routes_changed),
        h.div(".arrow", aria_hidden="true")["→"],
        _card(change.after, name, "Now", change.routes_changed),
    ]
    return h.div[cards, table] if table is not None else cards


def _interpretation(change: MemberChange, name: Names, note: Interpretation) -> h.Element:
    stop = change.stop
    evidence = (
        h.div(".plans")[
            suggested_routes(stop.before, name, "Before"), suggested_routes(stop.state, name, "Now")
        ]
        if change.routes_changed
        else account_comparison(change, name)
    )
    return h.details[
        h.summary(".interpret")[plain(note.question), " · AI interpretation"],
        h.aside(".note")[
            h.p[plain(note.explanation)], evidence, h.p[h.strong[plain(note.takeaway)]]
        ],
    ]


def _summary(
    stop: Stop,
    subject: SummarySubject,
    name: Names,
    note: Interpretation | None,
    comparison: h.Element | None,
) -> h.Element:
    change = member_change(stop, subject.member) if subject.member else None
    headline, detail = _describe(stop, change, name)
    highlight = subject.focused or (change is not None and change.routes_changed)
    return h.section(
        class_="change" if highlight else "change routine",
        data_at=stop.position,
        data_origins=" ".join(map(str, subject.origins)) if subject.origins else None,
        aria_label="What changed at this event",
    )[
        h.div(".change-main")[
            h.div[
                h.div(".caps")["What changed?"],
                h.h2[headline],
                h.p(".reason")[detail],
                h.p(".reason")[h.strong["Casebook · "], plain(stop.commentary)]
                if stop.commentary
                else None,
            ],
            _evidence(change, name) if change else None,
        ],
        _interpretation(change, name, note) if change and note else None,
        comparison,
    ]


def summaries(
    timeline: Timeline,
    stops: list[Stop],
    name: Names,
    pages: list[Page],
    comparison: h.Element | None,
) -> list[h.Element]:
    """Attach the case interpretation and comparison only to its review focus."""
    return [
        _summary(
            stop,
            subject,
            name,
            timeline.case.interpretation if subject.focused else None,
            comparison if subject.focused else None,
        )
        for stop in stops
        for subject in summary_subjects(stop, timeline.focus, pages)
    ]
