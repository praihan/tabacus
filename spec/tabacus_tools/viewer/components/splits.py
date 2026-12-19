"""Named agreements and the recorded expenses to which each definition applies."""

import htpy as h

from casebook import DatedDefinition, Member, ShareWeights
from casebook.declaration.actions import DefineTerms
from casebook.reporting import Names
from casebook.results import Snapshot

from .._formatting import day_label, percentage, record_label
from .._timeline import Stop
from .common import field, plain, proportions, token, versions


def agreement(weights: ShareWeights, name: Names) -> h.Element:
    """Show relative weights, retaining the numbers on invalid trial proposals."""
    total = sum(weights.values())
    drawable = total > 0 and min(weights.values()) >= 0
    return proportions(
        [(m, w, percentage(w, total) if drawable else f"× {w}") for m, w in weights.items()],
        name,
    )


def _applies_to(state: Snapshot, definition: DatedDefinition) -> tuple[str, ...]:
    return tuple(key for key, bill in state.expenses.items() if bill.definition == definition)


def _rows(terms: DefineTerms, stops: list[Stop], name: Names) -> list[h.Element]:
    definition = terms.definition

    def inputs(stop: Stop) -> tuple[DefineTerms, tuple[Member, ...], tuple[str, ...]] | None:
        current = next((d for d in stop.state.definitions if d.definition == definition), None)
        if current is None:
            return None
        # Definition equality includes the weights, but ignores their display order.
        return current, tuple(current.weights), _applies_to(stop.state, definition)

    rows = []
    for first, until, (current, _, bills) in versions(stops, inputs):
        weights = current.weights
        rows.append(
            h.details(
                data_from=first.position,
                data_until=until,
                data_members=" ".join(map(token, weights)),
            )[
                h.summary[
                    h.span[
                        h.strong[record_label(definition.split_id)],
                        h.span(".muted")[f"Effective {day_label(current.on)}"],
                    ],
                    h.strong[plain(definition.id)],
                    h.span(".expense-row")[agreement(weights, name)],
                ],
                h.div(".item-detail")[
                    [field(f"{name(m)}’s weight", str(w)) for m, w in weights.items()],
                    field("Applies to", ", ".join(map(record_label, bills)) or "No expenses yet"),
                ],
            ]
        )
    return rows


def splits(stops: list[Stop], name: Names) -> list[h.Element]:
    """Keep all definitions in ledger order, including those without a bill."""
    return [row for terms in stops[-1].state.definitions for row in _rows(terms, stops, name)]
