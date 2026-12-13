+++
status = "open"
areas = ["payments", "settlement"]
+++

# Next Saturday’s bank transfer clears Jo’s balance today

Maya buys a $160 shelf for herself and Jo. Jo schedules her $80 share
to leave her bank on December 19. On December 12, while she can still
cancel it, Jo enters a payment dated December 19.

**Member expectation.** A fresh model expected the group to show $80
outstanding and scheduled, so Jo would avoid sending twice. It expected
settlement when Maya received the money and the debt to remain if the bank
transfer failed. Both $80 shelf shares should stay the same.

**Design.** The payment rule says to record money once it changes hands.
It gives the date of the actual transfer. The supported ledger has one
payment state and the rule leaves future-date validation open.
[Payment rule](../../../tabacus-rules-of-engagement.md#payment)

**Observed behavior.** The December 12 entry is accepted and immediately
settles both members. It retains the December 19 payment date. Reusing the
same payment ID on confirmation is rejected. Entering the single bank
confirmation under a new ID instead makes Maya appear to owe Jo **$80 back**.
If they wait to enter it until December 19, one entry settles the bill.
The bank schedule and movement of money are story facts.
[Four replays](cases.py)

**Review question.** Should entering a clearly future-dated payment prompt
the member to record it after it clears? A UTC date alone is insufficient.
In the control, a genuine payment recorded Monday at 09:00 in UTC+13 has
a Sunday UTC recording instant. The investigation covers the simulator;
the entry screen’s date controls were untested.
