+++
kind = "ambiguity"
example = "crafts.discount"
control = "crafts.return"
+++

# A $60 store credit can leave Jo paying $10 or collecting $20

Maya uses credit from Jo’s return on a shared order. Treating it as
a discount gives Maya half the benefit of Jo’s return.

## Story

Maya buys $100 of craft supplies for Jo's stall. Jo reimburses her
in full. Jo returns $60 of unopened supplies. The shop gives Maya
$60 in store credit with no cash option. The next week they share
an $80 order equally. Maya uses up the credit and pays $20 by card.

## Expectation

An independent agent expected the credit to belong to Jo, with
Maya holding it for her. It expected Maya to pay Jo $20 after the
new purchase and was unsure about paying out cash before redemption.

## Rule

The [expense rule](../../../design/rules-of-engagement.md#expense)
puts money returned by a merchant on the original bill. It leaves
open whether an unredeemed store credit counts as money returned
and when a member should be able to collect against it.

## Comparison

The [three replays](cases.py) keep the $100 reimbursement.

| Treatment | Before redemption | After redemption |
| --- | --- | --- |
| Discount the new order to $20 | Settled | Jo pays Maya $10 |
| Reduce the old bill to $40 and credit Maya with paying $80 | Maya owes Jo $60 | Maya pays Jo $20 |
| Keep the old bill and count Jo's $60 toward the $80 order | Settled | Maya pays Jo $20 |

The first two treatments both record $120 of expenses but allocate
$30 differently. The last two agree only [after redemption](notes.md).

## Limit

The model has no store credit or refund entry. The third treatment
counts the credit again as spending, totaling $180 against $120 in
card charges. Nobody acts on an interim suggestion.
