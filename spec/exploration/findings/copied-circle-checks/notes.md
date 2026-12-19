# One transfer, two names for each ID

## 2026-12-17 · Research · Inspecting Studio’s check text

This display check used the original viewer scripts in
`spec/tabacus_tools/viewer/assets` at `106e837`. We rendered both runs,
parsed the evidence template in Node and loaded the scripts in the order
in `scripts.json`. We selected Studio with `openReplay`. At each event we compared
`eventTitle` with the output of `checkText` for the attached checks,
passing the member map from that event.

In the copied case, the paint purchase has both “Maya · Owes $40” and
“Maya · Collects $40”. The next event is “Jo paid Maya $40”. All four
of these checks passed there.

- Gross payment total from Maya to Jo · $40
- Payment count · 1
- Gross payment total from Jo to Maya · $40
- Payment count from Maya · 0

In the local case the first balance names Jo and both totals run from
Jo to Maya. The formatter in `checks.js` used the declared names in
individual balance checks and payment filters.
The [observations](../../../casebook/execution/observations.py) use the
selected Circle’s IDs. Finding verification repeats the observations.
We checked the original display text separately in JavaScript.
