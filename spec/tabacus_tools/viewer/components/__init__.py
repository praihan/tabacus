"""Build the story and replay from the same recorded Casebook evidence.

    Walkthrough
    ├── Story                     chapters.py
    └── Replay
        ├── Event summary         summary.py
        ├── History and receipts  history.py
        └── Ledger                ledger.py
            ├── Expenses          expenses.py
            ├── Payments          ledger.py
            ├── Splits            splits.py
            └── Members           members.py

common.py supplies shared elements and event ranges. _render.py
assembles the components' htpy fragments into one offline document.
"""
