"""Build the chapter reader and link each page to its replay destination.

A page's destination supplies both its illustration and the starting
point for Inspect replay. The browser reads the destination from
data-anchor, encoded as case index/Circle index/event/member token.

Several pages can share an anchor. The page index tells the browser
which narration to keep and where to return after exploring replay.
"""

from typing import assert_never

import htpy as h

from casebook import Member
from casebook.reporting import Names
from casebook.results import Snapshot

from .._changes import suggested_senders
from .._chapters import Page
from .._formatting import balance_label, event_title, money
from .._timeline import Stop
from .common import person, plain, suggested_routes, token
from .ledger import payment_row
from .members import account_comparison, members


def _payments(state: Snapshot, name: Names) -> h.Element:
    rows = [payment_row(key, payment, name) for key, payment in state.payments.items()]
    return h.div[
        h.div(".entries")[rows or h.p(".muted")["No payments recorded"]],
        h.div(".chapter-balances")[
            [h.div[name(m), h.strong[balance_label(a.cents)]] for m, a in state.balances.items()]
        ],
    ]


def _change(stop: Stop, name: Names) -> h.Element:
    """Align plans by sender, keeping senders who appear on only one side."""
    senders = suggested_senders(stop.before.suggestions, stop.state.suggestions)
    if not senders:
        return suggested_routes(stop.state, name, "Before and now")

    def destinations(state: Snapshot, sender: Member) -> h.Element:
        lines = [
            h.div(".destination")[person(t.recipient, name), h.strong[money(t.amount.cents)]]
            for t in state.suggestions
            if t.sender == sender
        ]
        return h.td[lines] if lines else h.td(".muted")["None"]

    return h.table(".plan-change")[
        h.caption(".caps")["Suggested payments"],
        h.thead[h.tr[h.th["Sender"], h.th["Before"], h.th["Now"]]],
        h.tbody[
            [
                h.tr[
                    h.th(scope="row")[person(sender, name)],
                    destinations(stop.before, sender),
                    destinations(stop.state, sender),
                ]
                for sender in senders
            ]
        ],
    ]


def _chapter(page: Page, number: int, count: int, name: Names) -> h.Element:
    """Keep narration and caption separate so replay can reuse them with its own evidence."""
    chapter = page.chapter
    stop, member = page.at.stop, page.at.member
    match chapter.visual:
        case "plan":
            visual = suggested_routes(stop.state, name, "Suggested payments")
        case "plan-change":
            visual = _change(stop, name)
        case "account":
            visual = account_comparison(stop, member, name)
        case "members":
            visual = h.div(".entries")[members(stop.state, name, selected=member)]
        case "payments":
            visual = _payments(stop.state, name)
        case _:
            assert_never(chapter.visual)
    match chapter.kind:
        case "chapter":
            label = f"Chapter {number} of {count}"
        case "comparison":
            label = "Comparison"
        case "assessment":
            label = "Storyteller’s assessment"
        case _:
            assert_never(chapter.kind)

    return h.div("#chapter-content")[
        h.div(".chapter-copy")[
            h.div(".chapter-label.caps")[label, " · ", name(member)],
            h.div(".caps.story-credit")[
                h.span(".byline")[name(member), "’s story"],
                h.span(".credit")[
                    "AI assessment" if chapter.kind == "assessment" else "AI narration"
                ],
            ],
            h.h2(".story-heading")[plain(chapter.title)],
            h.p(".reason")[plain(chapter.narration)],
        ],
        h.div(".chapter-evidence")[
            h.div(".chapter-sheet")[
                h.div("#chapter-event.together")[
                    h.span[f"Event {stop.position}"], h.strong[event_title(stop, name)]
                ],
                h.div("#chapter-view")[visual],
            ]
        ],
        h.details(".chapter-caption")[
            h.summary[plain(chapter.caption_label or "Story note")],
            h.p[plain(chapter.caption)],
        ]
        if chapter.caption
        else None,
    ]


def reader(title: str, source: str, pages: list[Page]) -> h.Element:
    """Build a tab and template for each page in narrative order.

    Only regular chapters count toward the displayed chapter number.
    """
    count = sum(page.chapter.kind == "chapter" for page in pages)
    number = 0
    tabs, content = [], []
    for i, page in enumerate(pages):
        at = page.at
        circle = list(at.run.initial).index(at.stop.group)
        member = token(at.member)
        name = Names(at.stop.state)
        subject = name(at.member)
        label = plain(page.label)
        numbered = page.chapter.kind == "chapter"
        if numbered:
            number += 1
        tabs.append(
            h.button(
                type="button",
                data_page=i,
                data_label=label,
                class_=None if numbered else "extra",
            )[h.span[f"{number:02}"] if numbered else None, label]
        )
        if i + 1 == len(pages):
            next_label = "Start over ↻"
        else:
            following = pages[i + 1]
            next_label = "Next →" if following.chapter.kind == "chapter" else f"{following.label} →"
        content.append(
            h.template(
                data_anchor=f"{page.case_index}/{circle}/{at.stop.position}/{member}",
                data_subject=subject,
                data_next=next_label,
            )[_chapter(page, number, count, name)]
        )

    return h.section("#reader", aria_label="Story")[
        h.div("#chapter-page")[
            h.div(".imprint.together")[h.strong["Tabacus"], h.span("#chapter-source")[source]],
            h.h1("#headline")[plain(title)],
            h.nav("#chapters", aria_label="Chapters")[tabs],
            content,
            h.div("#stage", aria_live="polite", aria_atomic="true"),
            h.footer(".chapter-actions.across")[
                h.button("#inspect", type="button")["Inspect replay"],
                h.div(".together")[
                    h.button("#back", type="button", aria_label="Previous chapter")["←"],
                    h.button("#next", type="button"),
                ],
            ],
        ],
        h.div("#inspecting.chapter-actions.across", hidden=True)[
            h.button("#return", type="button")["← Return to story"],
            h.span("#origin"),
        ],
        h.p("#chapter-error", role="alert", hidden=True)[
            "This chapter no longer matches the recorded event. Showing the full replay."
        ],
    ]
