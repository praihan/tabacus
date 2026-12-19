"""Share member accounts and ledger rows across consecutive events."""

import htpy as h

from casebook.declaration.actions import Pay
from casebook.reporting import Names
from casebook.results import PaymentFacts

from .._formatting import day_label, money, recorded_action, recorded_at
from .._timeline import Stop
from .common import payment_route, person, plain, token
from .expenses import expenses
from .members import account_versions, member_row
from .splits import splits


def _group_facts(stop: Stop, name: Names) -> h.Element:
    state = stop.state
    total = sum(b.charge.cents for b in state.expenses.values())
    return h.dl(data_label="Group expenses", data_amount=money(total, fixed=True))[
        [
            h.dd[f"{name(t.sender)} → {name(t.recipient)} {money(t.amount.cents)}"]
            for t in state.suggestions
        ]
    ]


def payment_row(
    key: str, payment: PaymentFacts, name: Names, *, position: int | None = None
) -> h.Element:
    """A transfer appears for the sender and recipient from its acceptance onward."""
    sender, recipient = payment.sender, payment.recipient
    recording = payment.recording
    return h.details(data_from=position, data_members=f"{token(sender)} {token(recipient)}")[
        h.summary[
            h.span[
                h.strong[f"{name(sender)} paid {name(recipient)}"],
                h.span(".muted")[
                    f"Paid {day_label(payment.day)} · Entered {day_label(recording.at)}"
                ],
            ],
            h.strong[money(payment.amount.cents)],
        ],
        h.div(".item-detail")[
            payment_route(sender, recipient, name),
            h.div(".across")[h.span["Payment"], h.span[plain(key)]],
            h.div(".across")[
                h.span[f"Recorded by {name(recording.member)}"],
                h.span[recorded_at(recording.at)],
            ],
        ],
    ]


def _payments(stops: list[Stop], name: Names) -> list[h.Element]:
    # Payments cannot be edited. Read the final mapping once, in acceptance order.
    payments = stops[-1].state.payments
    rows = []
    for stop in stops:
        if stop.attempt and stop.before is not stop.state:
            action = recorded_action(stop.attempt).action
            if isinstance(action, Pay):
                rows.append(
                    payment_row(action.id, payments[action.id], name, position=stop.position)
                )
    return rows


def ledger(stops: list[Stop], name: Names) -> h.Element:
    """Build one list per section with event ranges and eligible members on each row."""
    initial = stops[0].state
    members = [*initial.balances, None]
    return h.section(aria_label="Member experience")[
        h.div(".across.heading.identity")[
            h.span(".caption")["View as"],
            h.div(".people", role="group", aria_label="View as")[
                [
                    h.button(
                        type="button",
                        data_member=token(m),
                        data_id=str(m.id) if m else None,
                        data_name=plain(m.name) if m else None,
                    )[person(m, name) if m else "Group"]
                    for m in members
                ]
            ],
        ],
        h.div(".app")[
            h.div(".app-top", aria_live="polite")[
                h.div(".across")[
                    h.span(".app-title")[plain(initial.name)],
                    [
                        h.span(".app-user", data_for=token(m))[name(m) if m else "Whole group"]
                        for m in members
                    ],
                ],
                h.div(".app-facts")[
                    h.dl[h.dt, h.dd(".app-amount")],
                    h.dl(".app-plan")[h.dt, h.dd],
                ],
                h.template("#group-facts")[[_group_facts(s, name) for s in stops]],
            ],
            h.nav(".tabs", aria_label="Group records")[
                h.button(type="button", data_view="expenses")["Expenses"],
                h.button(type="button", data_view="payments")["Payments"],
                h.button(type="button", data_view="splits")["Splits"],
                h.button(type="button", data_view="members")["Members"],
            ],
            h.div(".entries", data_section="expenses")[
                expenses(stops, name),
                h.div(".empty")["No expenses to show at this point."],
            ],
            h.div(".entries", data_section="payments")[
                _payments(stops, name),
                h.div(".empty")["No payments to show at this point."],
            ],
            h.div(".entries", data_section="splits")[
                splits(stops, name),
                h.div(".empty")["No splits to show at this point."],
            ],
            h.div(".entries", data_section="members")[
                [member_row(list(account_versions(stops, m)), name) for m in initial.balances]
            ],
        ],
    ]
