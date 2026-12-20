"""Pair each event's explanation with evidence for the selected perspective.

Switching members changes the evidence while preserving the author's
narration and Casebook commentary.

    _evidence()   Changes by member and bill        ──┐
                                                     ├─► evidence.js
    Members tab   Balances and suggested payments  ──┘

The browser combines both sources to compare values before and after
the event. Individual bill changes travel with the event because
member accounts contain only the total share.
"""

from collections.abc import Iterable

import htpy as h

from casebook import Member
from casebook.reporting import Names
from casebook.results import Rejected

from .._changes import changed_transfers, share_changes, suggested_senders
from .._formatting import event_title, money, record_label, unchanged_reason
from .._timeline import Stop, Timeline
from .common import plain, token


def _tokens(members: Iterable[Member]) -> str:
    return " ".join(map(token, members))


def _evidence(stop: Stop) -> h.Element:
    """Track changed senders for group view and both parties for personal view.

    Include senders from both plans so removed suggestions remain visible.
    """
    old, new = stop.before, stop.state
    senders = suggested_senders(old.suggestions, new.suggestions)
    balances = (m for m, v in new.balances.items() if old.balances[m] != v)
    transfers = changed_transfers(old.suggestions, new.suggestions)
    changed_senders = {t.sender for t in transfers}
    changed_plans = changed_senders | {t.recipient for t in transfers}
    return h.div(
        ".member-change",
        aria_live="polite",
        aria_atomic="true",
        data_senders=_tokens(senders),
        data_changed_balances=_tokens(balances),
        data_changed_plans=_tokens(m for m in new.balances if m in changed_plans),
        data_changed_senders=_tokens(m for m in senders if m in changed_senders),
    )[
        h.span(".event-reference")[f"Event {stop.position}"],
        h.h3(".proof-heading"),
        h.div(".proof-fields"),
        h.template[
            [
                h.span(
                    data_members=_tokens(members),
                    data_before=money(before.cents) if before is not None else "—",
                    data_now=money(now.cents) if now is not None else "—",
                )[f"{record_label(key)} share"]
                for key, before, now, members in share_changes(stop)
            ]
        ],
    ]


def _summary(
    stop: Stop, name: Names, subject: str | None, note: str | None, comparison: h.Element | None
) -> h.Element:
    """Keep Casebook commentary separate when chapter narration replaces a direct note."""
    status = None
    if stop.attempt and not stop.attempt.committed:
        label = "Edit rejected" if isinstance(stop.attempt.observation, Rejected) else "Trial only"
        status = h.p(".reject")[
            f"{label}. The ledger is unchanged. {unchanged_reason(stop.attempt)}"
        ]
    return h.section(
        ".change", data_at=stop.position, data_subject=subject, aria_label=f"Event {stop.position}"
    )[
        h.div(".authored")[
            h.div(".recorded")[
                h.div(".caps.story-credit")[h.span(".byline")["Recorded event"]],
                h.h2(".story-heading")[event_title(stop, name)],
            ],
            status,
            h.p(".casebook")[h.strong["Casebook · "], plain(stop.commentary)]
            if stop.commentary
            else None,
            h.div(".story-links")[
                h.details(".direct-note")[h.summary[f"About {subject} · AI note"], h.p[plain(note)]]
                if note
                else None,
                comparison,
            ],
        ],
        _evidence(stop),
    ]


def summaries(
    timeline: Timeline, stops: list[Stop], name: Names, comparison: h.Element | None
) -> list[h.Element]:
    """Build a field template and a summary per event in this Circle.

    Only the focused event receives the note and comparison link, even
    when other attempts share its snapshot.
    """
    focus = timeline.focus
    result = [
        h.template("#field")[
            h.div(".field")[
                h.span(".field-label"),
                h.div(".reading")[
                    h.span(".only-read")["Previously "],
                    h.del_,
                    h.span(".current")[
                        h.span(".toward", aria_hidden="true")["→"],
                        h.span(".only-read")["Now "],
                        h.strong,
                    ],
                    h.span(".same")["· Unchanged"],
                ],
            ]
        ]
    ]
    for stop in stops:
        focused = focus and focus.stop is stop
        note = timeline.case.note if focused else None
        subject = name(focus.member) if focus and note else None
        result.append(_summary(stop, name, subject, note, comparison if focused else None))
    return result
