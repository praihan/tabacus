"""Six chapter illustrations over exact, pre-resolved Casebook destinations."""

from typing import assert_never

import htpy as h

from casebook import Member
from casebook.results import Snapshot

from .._chapters import Page
from .._formatting import Names, balance_label, event_title, money
from .._presentation import Receipt
from .._timeline import Stop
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


def _chapter(page: Page, number: int, count: int, name: Names) -> h.Element:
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
        case Receipt(expense=key):
            assert page.reference is not None
            visual = receipt_scene(key, page.at, page.reference)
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
            h.div("#chapter-label.caps")[label, " · ", name(member)],
            h.h2("#chapter-title")[plain(chapter.title)],
            h.p("#narration")[plain(chapter.narration)],
        ],
        h.div(".chapter-evidence")[
            h.div(".chapter-sheet")[
                h.div("#chapter-event.together")[
                    h.span[f"Event {stop.position}"], h.strong[event_title(stop, name)]
                ],
                h.div("#chapter-view")[visual],
            ]
        ],
        h.p("#chapter-caption")[plain(chapter.caption)] if chapter.caption else None,
    ]


def reader(title: str, source: str, pages: list[Page], indices: dict[int, int]) -> h.Element:
    """Build the reader once. Inspect links use only validated destinations."""
    count = sum(page.chapter.kind == "chapter" for page in pages)
    number = 0
    tabs, content = [], []
    for i, page in enumerate(pages):
        at = page.at
        case = indices[id(at.run)]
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
                data_anchor=f"{case}/{circle}/{at.stop.position}/{member}",
                class_=None if numbered else "extra",
            )[h.span[f"{number:02}"] if numbered else None, label]
        )
        if i + 1 == len(pages):
            next_label = "Start over ↻"
        else:
            following = pages[i + 1]
            next_label = "Next →" if following.chapter.kind == "chapter" else f"{following.label} →"
        caption_label = page.chapter.caption_label
        content.append(
            h.template(
                data_case=case,
                data_circle=circle,
                data_position=at.stop.position,
                data_member=member,
                data_subject=subject,
                data_next=next_label,
                data_origin=f"From “{label}” · {subject}’s story",
                data_kind=page.chapter.kind,
                data_caption_label=plain(caption_label) if caption_label else None,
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
