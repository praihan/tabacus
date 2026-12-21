# Sending one payment for both bills

## 2026-12-20 · Research · Paying the full debt and sending $10 more

Jo alone owes money. The two suggestions are $60 to Maya and $80
to Leo. Only Maya receives a transfer. The [amount rule](../../../design/payments.md#amounts)
compares what Jo sends with the sum she owes.

I tried two changes separately in local replays. All 40 accepted
stories passed each change.

- When the sender pays at least the total on a list of several
  recipients, apply the list in full to balances, leaving any excess
  with the real recipient. Keep the transfer itself in history.
  Both new stories first fail at step 16. Maya appears settled at
  $140 and owes just $10 at $150. Each result hides $80 due to Leo.
- Limit a transfer to the sum of the sender’s several suggestions.
  In `concert.ten_extra`, step 13 finds only $140 recorded for Maya.
  Jo loses $10 in credit.

The [accepted payment order](../../../scenarios/settlement/test_payment_order.py)
uses two separate transfers for the suggested amounts.
The extra $10 above is money Jo intends to count in the Circle.
