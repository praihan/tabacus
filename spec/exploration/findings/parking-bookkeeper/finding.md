+++
kind = "coverage"
example = "parking.member"
control = "parking.outside"
+++

# Lee can correct the parking bill without paying for a space

Lee’s first correction can leave Jo owing $75 or collecting $75.
Either way, the second settles both housemates. Lee’s own balance
stays at zero.

## Story

Maya pays $600 for a space. Jo uses it three days out of eight
and has already sent Maya $225. Maya enters the payment correctly
but puts the bill down as $400 split in half. Lee spots both errors.

## Rule

[Any member](../../../design/ledger.md#edits)
can enter or edit an expense.
[Corrections](../../../design/splits.md#changes)
to a named split are open to every member too. The payment stands.

## Comparison

Jo starts with $25 to collect. The [replays](cases.py) check both
orders. Correcting the price first leaves Jo owing $75. Correcting
the agreement first leaves her $75 to collect. Only the second order
catches an edit that [reuses the original halves](notes.md).

Lee can also enter the original records. Outside the Circle both edits
fail. The accepted [recording](../../../scenarios/payments/test_recording.py)
and [membership](../../../scenarios/groups/test_scope.py) checks cover
payments. All 40 stories missed restrictions on bill and split editors.

What if Jo pays the $200 shown before Lee’s corrections? After the
same edits she owes $25. In `parking.second_payment` she pays that
amount and both payments remain on record. Reloading the original
price at that point would tell Maya to send $75 back. Reloading the
old halves instead would tell Jo to send another $75.

## Limit

This tests who may act in a Circle with fixed membership. It says
nothing about how the housemates would learn of an edit or contest it.
