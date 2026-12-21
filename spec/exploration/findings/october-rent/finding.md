+++
kind = "coverage"
example = "splits.correct_middle_month"
+++

# Correcting October rent in the wrong month could reverse a $100 payment

Jo owes Maya another $100 after fixing October. Applying exactly
the same correction to September would leave Maya owing Jo $150.

## Story

Maya pays $1,000 each month. Jo sends $1,500 for three months of
rent. That settles her recorded shares of $750, $500 and $250.
They spot one mistake. Jo’s October share should have been $600.

## Rule

[Correcting a definition](../../../design/splits.md#changes) changes
the expenses that use it. September and November keep their own terms.
Jo’s [payment still counts](../../../design/balances.md#corrections).

## Comparison

The [accepted correction](../../../scenarios/splits/test_corrections.py)
targets the first definition. All 40 accepted stories and 210 earlier
research stories passed when I simulated always editing the earliest
effective definition of the chosen split.

The [three-month story](cases.py) checks the shares and definition
of each bill on both sides of the edit. It caught the mistake on
September’s shares. Changing only the target month gives these results.

| Month set to 60% for Jo | Total share for Jo | Suggested payment |
| --- | ---: | --- |
| September | $1,350 | Maya pays Jo $150 |
| October | $1,600 | Jo pays Maya $100 |
| November | $1,850 | Jo pays Maya $350 |

A second definition for [the same date](../../../design/splits.md#dates)
must fail even after November begins. At step 28 Maya tries to enter
the old halves for October 1 under another ID. The $100 remains due.
Silently replacing October’s correction would erase that debt.

## Limit

The model applies the October correction correctly. September and
November were separate comparisons using the rules API. The accepted
story already catches a shortcut that always edits the latest terms.
