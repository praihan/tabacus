## 2026-12-20 · Research · One-off quantities

The [accepted weight check](../../../scenarios/splits/test_participants.py)
passes zero to a named split. On a one-off expense, a separate input
conversion could discard a zero, raise every count below one to one,
or take the absolute value of each count. I tried each change separately
on the one-off charge path before it reached the rules. All 40 accepted
stories still passed. The first two changes let the zero through in
`expenses.meal_counts`. The third let −2 through as two meals for Lee,
leaving Jo with a $30 share against her $20 payment.

These are simulated conversions. The model rejects both invalid counts
before they enter the history. The story reuses the ID for the valid
split and checks both card amounts and the only suggested payment.
