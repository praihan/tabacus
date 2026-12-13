# Reusable experiment searches

Start in `spec/` with its Python environment. Run a module with the arguments
in the table, for example `python -m exploration.experiments.scheduled_grid 4 8 --debtors 2`.
Each module documents its assumptions and accepts `--help`. Amounts use $10
units unless specified. Counts describe the tested inputs only.

| When to rerun | Module and example arguments | Evidence |
| --- | --- | --- |
| Check that paying any suggestion in full preserves every unpaid instruction | [full_payment_grid](full_payment_grid.py) `grid 5 3` | [007](../findings/007-full-payment/notes.md) |
| Check who has to forward money when only one sender keeps the old plan | [scheduled_grid](scheduled_grid.py) `4 8 --debtors 2` | [008](../findings/008-scheduled-payment/notes.md) |
| Find bystanders whose instructions change after a contribution correction | [contribution_changes](contribution_changes.py) `5 3` | [013](../findings/013-unrelated-receipt/notes.md) |
| Find returns that differ from reversing the original transfers | [return_routes](return_routes.py) `3 3 8` | [015](../findings/015-return-routes/notes.md) |
| Test an alternative tie-break for busy senders, including later refreshes | [workload_refresh](workload_refresh.py) `3 6 --orders` | [017](../findings/017-lunch-transfers/notes.md) |
| Find fee changes that reveal a swapped roster | [class_rosters](class_rosters.py) `3 2` (pupils and weight cap) | [018](../findings/018-class-rosters/finding.md) |
| Check whether extra payments reduce sends alone or satisfy both workload limits | [workload_limits](workload_limits.py) `3 4 10 --through` | [019](../findings/019-market-receipts/notes.md) |
| Independently check feasible workloads and the simulator across member orders | [workload_tables](workload_tables.py) `3 3 8 --ordered --through` | [019](../findings/019-market-receipts/finding.md) |
| Test instructions that survive at both endpoints of a bank schedule | [bank_outcomes](bank_outcomes.py) `5 5` or `6 4 --banks 3` | [025](../findings/025-two-bank-installments/notes.md) |
| Compare paying between dated edits with waiting for all corrections | [save_sequences](save_sequences.py) `3 3` or `3 2 --cap 2 --prices 4571 6118` (cents) | [026](../findings/026-rehearsal-payments/finding.md) |
| Test whether two individually efficient payments still work together | [joint_bank_choice](joint_bank_choice.py) `5 4` | [027](../findings/027-pastry-payments/notes.md) |
| Find gaps between efficient amounts for one recipient | [recipient_amounts](recipient_amounts.py) with no arguments for the cent sweep, or `4 8` | [031](../findings/031-amount-to-cy/finding.md) |

[Balance helpers](_balances.py) build inputs and call the public simulator.
[Settlement helpers](_settlement.py) compute the minimum transfer count
independently. A search can model choices outside the app. Check the actual
ledger changes in Casebook before drawing a product conclusion.

Follow the [explorer's retention guidance](../EXPLORER.md#3-test-the-boundary).
Start new probes in `exploration/scratch/` and store raw output in
`exploration/runs/`. Keep findings and their dated notes as the record of
what happened. Original search tables and retired scripts remain available
in Git at `6d8dd20`.
