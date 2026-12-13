+++
status = "accepted"
areas = ["payments", "settlement"]
findings = [2]
folded_into = []
+++

# Use the existing tie-break after a partial payment

On 2026-12-12 the owner decided to use the ordinary settlement rule when
a partial payment creates a tie. The group’s current balances and member
IDs determine which shortest plan it sees.

After Bo pays half, keeping Ana’s original recipient would also settle the
group in two payments. Preferring that plan would require knowing the earlier
suggestion, and groups with identical balances and IDs could get different
instructions. The owner judged keeping Ana’s recipient steady insufficient
reason for that complexity. Evidence that a switch between equally short
plans causes members to make avoidable transfers could warrant another look.
See the [lunch payment replays](../findings/002-partial/cases.py).
