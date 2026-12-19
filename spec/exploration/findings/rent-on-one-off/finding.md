+++
kind = "coverage"
example = "flat.one_off_first"
control = "flat.rent_first"
+++

# Saving October rent before the agreement is ready can reverse a $50 payment

Jo owes Maya $50 even after they correct their October rent agreement.
Entering the same bill using that agreement leaves Jo with $50 to
collect. The split looked like equal halves in both cases.

## Story

Rent is the flat’s default split. Its first definition starts in
November. Maya pays $1,000 for October rent and enters the bill late.
Maya and Jo also add the missing October definition at 50/50.
Jo pays Maya $450. They then correct the October agreement to 60%
for Maya and 40% for Jo.

## Expectation

An independent agent expected Jo to owe another $50 on a one-off
bill. It also identified a possible misunderstanding if Maya chose
equal shares only because October terms were unavailable.

## Rule

The [default](../../../design/member-experience.md#default-split)
preselects a choice when the bill is entered. Without October terms,
the form starts on One-off. Saving [one-off equal shares](../../../design/rules-of-engagement.md#named-split-definition)
keeps that agreement on the bill. Adding matching Rent terms later does not link it.

## Comparison

The [stories](cases.py) give the bill and definition the same recording
instant. Jo's $450 payment counts throughout.

| Entered first | Saved choice | Jo's share after correction |
| --- | --- | ---: |
| Bill | One-off | $500 |
| Terms | Rent | $400 |
| Terms | One-off | $500 |

The [accepted breakfast and lunch](../../../scenarios/splits/test_bill_dates.py)
get new terms with different weights. All 40 accepted stories
missed a [simulated mistake](notes.md) that linked an existing
one-off bill when the new agreement matched it exactly.

## Limit

The model and Casebook take the saved choice explicitly. The form
and its default selection remain untested.
