+++
kind = "surprise"
example = "copies.two_more"
control = "copies.three_more"
+++

# More people share the same $19.99 fee and Ada’s one page gets more expensive

Ada has already paid 13¢. When Eli includes his own two pages in
the split, the price per page falls, but Ada’s share rises to 14¢.
Tabacus suggests she send a penny to Bea.

## Story

Eli pays a flat fee covering up to 150 pages. Ada prints one, Bea
13 and Cal 133. They reimburse Eli by page count. After everyone
settles, Eli adds himself to the named split for his missing pages.

## Expectation

After the initial search, an independent agent given the story
expected only refunds because the price per page fell. It also worked
out that rounding the full fee again could give Ada a higher share.

## Rule

The [correction](../../../design/rules-of-engagement.md#dates-and-corrections)
recalculates the whole bill. [Rounding](../../../design/rules-of-engagement.md#expense)
awards two leftover cents both times. At 147 pages, Bea and Cal win
them. At 149, Eli takes the first and Ada beats Bea for the second
by just 1/149 of a cent. No remainders tie.

## Comparison

The [replays](cases.py) keep the same $19.99 of reimbursements. With
two extra pages Eli owes 27¢, but Bea and Cal need 28¢ between them.
Ada pays the difference. With three extra pages Eli owes 40¢, covers
both refunds and Ada remains settled.

Across three fees, **three of four original members can owe more**.
In the [second print job](cases.py), Eli adds one page to the 200
already counted. A different person loses a penny on each fee.
Ada, Bea and Cal each owe Dee 1¢ and Eli owes her 6¢. Keeping just
the binding fee on a one-off split leaves Bea settled.

## Limit

On one bill, at most half the original participants can pay more,
each by at most 1¢. [Several bills](notes.md) can affect all but one.
