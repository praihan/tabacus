"""Can a suggestion that survives all bank installments still cost extra in between?

Run python -m exploration.experiments.bank_outcomes 5 5 from spec.
Use 7 3 --banks 3 for three installments. Amounts are in $10 units.
Distinct senders each schedule part of an original suggestion. For each
other sender's instruction shown both before and after all confirmations,
try every intermediate outcome. Both searches measure extra payments.
The two-bank search also counts changes that only affect the displayed
plan. Timing and bank commitments are assumptions.
"""

import argparse
from collections import Counter
from dataclasses import dataclass, field
from itertools import combinations, product

from exploration.experiments._balances import Balances, Leg, after, states, suggested
from exploration.experiments._settlement import settlement

from ._result import Result, show


@dataclass
class Stats:
    groups: int = 0
    schedules: int = 0
    disappears: int = 0
    extra: Counter[int] = field(default_factory=Counter)
    """Count matching instructions by their worst extra cost across intermediate outcomes."""
    witness: tuple | None = None


def outcomes(balances: Balances, banks: tuple[Leg, ...]) -> list[Balances]:
    """Each bit of the list index records whether the corresponding bank cleared."""
    results = [balances]
    for payment in banks:
        results += [after(state, payment) for state in results]
    return results


def extra_cost(state: Balances, payment: Leg, cleared: int) -> int:
    """Measure the cost of keeping one old payment even if a tie now hides it.

    Forcing an affordable payment can join two balanced groups. That costs
    at most two transfers, or one if a member settles or only one bank cleared.
    """
    a, b, amount = payment
    assert amount <= min(-state[a - 1], state[b - 1])
    extra = 1 + settlement(after(state, payment))[0] - settlement(state)[0]
    bound = 1 if cleared == 1 or amount in (-state[a - 1], state[b - 1]) else 2
    assert 0 <= extra <= bound
    return extra


def measure(balances: Balances, stats: Stats, banks: int) -> None:
    """Count each schedule once and each unaffected sender's matching instruction once."""
    stats.groups += 1
    if sum(v < 0 for v in balances) <= banks:
        return
    original = suggested(balances)
    eligible = [leg for leg in original if leg[2] >= 2]
    for selected in combinations(eligible, banks):
        senders = {a for a, _, _ in selected}
        if len(senders) != banks:
            continue
        candidates = [leg for leg in original if leg[0] not in senders]
        for amounts in product(*(range(1, x) for _, _, x in selected)):
            payments = tuple((a, b, x) for (a, b, _), x in zip(selected, amounts, strict=True))
            snapshots = outcomes(balances, payments)
            final = suggested(snapshots[-1])
            stats.schedules += 1
            for candidate in candidates:
                if candidate not in final:
                    continue
                intermediate = snapshots[1:-1]
                costs = tuple(
                    extra_cost(state, candidate, index.bit_count())
                    for index, state in enumerate(intermediate, 1)
                )
                worst = max(costs)
                # Only the two-bank comparison needs the actual intermediate tie-breaks.
                # A positive cost already proves that the original instruction disappeared.
                if banks == 2 and (
                    worst or any(candidate not in suggested(s) for s in intermediate)
                ):
                    stats.disappears += 1
                if worst > max(stats.extra, default=0):
                    stats.witness = balances, original, payments, candidate, costs
                stats.extra[worst] += 1


def search(members: int, limit: int, banks: int = 2, sample: int | None = None) -> Result:
    if banks not in (2, 3) or members < banks + 3 or limit < 2:
        raise ValueError("Allow a further sender, two creditors and a limit >= 2.")
    stats = Stats()
    for balances in states(members, limit, sample):
        measure(balances, stats, banks)
    counts: dict[str, object] = {
        "groups": stats.groups,
        "schedules": stats.schedules,
        "matching_instructions": stats.extra.total(),
        "extra_transfer": stats.extra.total() - stats.extra[0],
        "worst_extra_transfers": dict(stats.extra),
    }
    if banks == 2:
        counts["disappeared"] = stats.disappears
    example = None
    if stats.witness:
        example = dict(
            zip(
                ("balances", "original", "installments", "instruction", "costs"),
                stats.witness,
                strict=True,
            )
        )
    return Result(
        "bank_outcomes",
        {"members": members, "limit": limit, "banks": banks, "sample": sample, "unit_cents": 1000},
        "matching_instructions",
        counts,
        example,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("members", type=int)
    parser.add_argument("limit", type=int)
    parser.add_argument("--banks", type=int, choices=(2, 3), default=2)
    parser.add_argument("--sample", type=int)
    args = parser.parse_args()
    if (
        args.members < args.banks + 3
        or args.limit < 2
        or (args.sample is not None and args.sample < 1)
    ):
        parser.error("Allow a further sender, two creditors, a limit >= 2 and a positive sample.")
    show(search(args.members, args.limit, args.banks, args.sample))


if __name__ == "__main__":
    main()
