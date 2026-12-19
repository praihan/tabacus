"""Six chapter illustrations over exact, pre-resolved Casebook destinations."""

from typing import assert_never

import htpy as h

from casebook import Member
from casebook.results import Snapshot

from .._changes import member_change
from .._chapters import Page
from .._formatting import Names, balance_label, event_title, money
from .._presentation import Receipt
from .._timeline import Destination, Stop
from .common import person, plain, suggested_routes, token
from .ledger import payment_row
from .members import account_comparison, members
from .receipts import receipt_scene


def _payments(state: Snapshot, name: Names) -> h.Element:
    rows = [payment_row(key, payment, name) for key, payment in state.payments.items()]
    return h.div[
        h.div(".entries")[rows or h.p(".muted")["No payments recorded"]],
        h.div(".chapter-balances")[
            [h.div[name(m), h.strong[balance_label(a.cents)]] for m, a in state.balances.items()]
        ],
    ]


def _change(stop: Stop, name: Names) -> h.Element:
    """Align by sender while preserving the order and amounts of all their transfers."""
    senders = dict.fromkeys(t.sender for t in (*stop.before.suggestions, *stop.state.suggestions))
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


def _chapter(page: Page, number: int, count: int, case: int, next_label: str) -> h.Element:
    chapter = page.chapter
    stop, member = page.at.stop, page.at.member
    name = Names(stop.state)
    match chapter.visual:
        case "plan":
            visual = suggested_routes(stop.state, name, "Suggested payments")
        case "plan-change":
            visual = _change(stop, name)
        case "account":
            visual = account_comparison(member_change(stop, member), name)
        case "members":
            visual = h.div(".entries")[members(stop.state, name, selected=member)]
        case "payments":
            visual = _payments(stop.state, name)
        case Receipt(expense=key):
            assert page.reference is not None
            visual = receipt_scene(key, page.at, page.reference)
        case _:
            assert_never(chapter.visual)
    match page.kind:
        case "chapter":
            label = f"Chapter {number} of {count}"
        case "comparison":
            label = "Comparison"
        case "assessment":
            label = "Storyteller’s assessment"

    return h.template(
        data_case=case,
        data_circle=list(page.at.run.initial).index(stop.group),
        data_position=stop.position,
        data_member=token(member),
        data_next=next_label,
        data_origin=f"From “{page.label}” · {name(member)} · Event {stop.position}",
    )[
        h.div("#chapter-content")[
            h.div(".chapter-copy")[
                h.div("#chapter-label.caps")[label, " · ", name(member)],
                h.h2("#chapter-title")[plain(chapter.title)],
                h.p("#narration")[plain(chapter.narration)],
            ],
            h.div(".chapter-evidence")[
                h.div(".chapter-sheet")[
                    h.div("#chapter-event")[
                        h.span[f"Event {stop.position}"], h.strong[event_title(stop, name)]
                    ],
                    h.div("#chapter-view")[visual],
                ]
            ],
            h.p("#chapter-caption")[plain(chapter.caption)] if chapter.caption else None,
        ]
    ]


def reader(title: str, source: str, pages: list[Page], indices: dict[int, int]) -> h.Element:
    """Build the reader once. Inspect links use only validated destinations."""

    def anchor(at: Destination) -> str:
        circle = list(at.run.initial).index(at.stop.group)
        return f"{indices[id(at.run)]}/{circle}/{at.stop.position}/{token(at.member)}"

    count = sum(page.kind == "chapter" for page in pages)
    tabs, content = [], []
    for i, page in enumerate(pages):
        numbered = page.kind == "chapter"
        # Equal-looking receipts may refer to different events. Bind both ends to the revision.
        reference = None
        if isinstance(page.chapter.visual, Receipt):
            assert page.reference is not None
            reference = f"{anchor(page.reference)}/{page.chapter.visual.expense}"
        tabs.append(
            h.button(
                type="button",
                data_page=i,
                data_label=plain(page.label),
                data_anchor=anchor(page.at),
                data_reference=reference,
                class_=None if numbered else "extra",
            )[h.span[f"{i + 1:02}"] if numbered else None, plain(page.label)]
        )
        if i + 1 == len(pages):
            next_label = "Start over ↻"
        else:
            following = pages[i + 1]
            next_label = ("Next" if following.kind == "chapter" else following.label) + " →"
        content.append(_chapter(page, i + 1, count, indices[id(page.at.run)], next_label))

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
