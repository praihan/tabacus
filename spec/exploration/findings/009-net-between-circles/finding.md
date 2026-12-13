+++
status = "open"
areas = ["groups", "payments", "settlement"]
+++

# Jo sends the agreed $20 difference. Both Circles still ask for $50.

In Home, Maya paid $70 for Jo’s lamp. In Studio, Jo paid $50 for Maya’s
microphone. They agree in writing that one $20 transfer from Jo to Maya
squares both purchases. Jo sends it once.

**Member expectation.** A fresh model given the story expected to owe nothing
more. It would record the $20 once, mark both purchases settled and keep
each full receipt in its original account with the agreement explaining why.

**Design.** Each Circle settles independently. A payment records the actual
sender, recipient and amount intended for that Circle. The supported entries
have no way to record the members’ agreement to offset opposite debts.
[Group and payment rules](../../../tabacus-rules-of-engagement.md)

| How the real money is recorded | Home | Studio |
| --- | --- | --- |
| Jo applies all $20 to Home | Jo owes Maya $50 | Maya owes Jo $50 |
| Jo applies $10 to each | Jo owes Maya $60 | Maya owes Jo $60 |
| Jo applies all $20 to Studio | Jo owes Maya $70 | Maya owes Jo $70 |

**Observed behavior.** All 2,001 cent allocations left equal opposite
balances. After the all-Home entry, actually sending the two suggested $50
payments settles both. If the same purchases are in one Circle, the original
$20 settles it. When both debts go in the same direction, Jo can instead
send $120 once and record its $70 and $50 portions in their respective Circles.
Casebook verifies the entries. The written agreement and number of bank
transactions come from the story. [Three replays](cases.py)

**Review question.** When members explicitly agree to net across Circles,
should the app explain the remaining balances or support recording the
agreement? An explanation can prevent a needless exchange of $50. Showing
both Circles as settled would require representing the offset in each ledger.
