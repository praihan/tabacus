"""Regression tests for the settlement search."""

from tabacus_rules import MemberId, PositiveCents, Transfer
from tabacus_rules.balances import _settle


def test_forced_payments_follow_member_id_order_in_both_directions() -> None:
    jo, maya, leo = MemberId(1), MemberId(2), MemberId(3)
    ten, twenty = PositiveCents(1_000), PositiveCents(2_000)

    balances = {leo: 2_000, jo: -3_000, maya: 1_000}
    assert _settle(balances) == (
        Transfer(jo, maya, ten),
        Transfer(jo, leo, twenty),
    )

    reversed_balances = {member: -balance for member, balance in balances.items()}
    assert _settle(reversed_balances) == (
        Transfer(maya, jo, ten),
        Transfer(leo, jo, twenty),
    )
