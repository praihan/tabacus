# Review notes for 003

## 2026-12-12 · Paying in reverse order

The reviewer selected 003 for the Casebook at 2026-12-13 01:09:41 UTC.
The accepted [settlement.second_recipient_first](../../../scenarios/settlement/test_payment_order.py)
was recorded at 2026-12-13 01:11:28 UTC.

Members can pay in any order. Jo pays Leo before Maya. Leo settles,
Maya's original $30 stays due, and the final payment settles everyone.
This example covers an existing rule.
