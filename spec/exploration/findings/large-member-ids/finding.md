+++
kind = "coverage"
example = "groceries.adjacent"
control = "groceries.apart"
+++

# Ana owes $40 but the research viewer also gives her Jo’s $60 payment

Two distinct member IDs become the same number when the viewer reads
the replay. Ana sees both instructions and Jo sees none. Casebook
still assigns the right payment to each person.

## Story

Maya pays $100 for groceries. Ana owes her $40 and Jo owes her $60.
Jo sends $60 first. The replay is marked to open on Jo before she pays.

## Rule

[Group-member IDs](../../../design/rules-of-engagement.md#groups-and-members)
identify the people throughout the ledger. The Python model accepts
both IDs. The [viewer](../../../tabacus_tools/README.md) presents the
same recorded facts.

## Comparison

The [replays](cases.py) check both suggestions and who actually paid.
In `groceries.adjacent` the viewer opens on Ana, gives her both
instructions and credits her with Jo’s $60. Increasing Jo’s ID by one
restores Jo’s account and the correct instructions.

Even one large ID can break the lookup. In `groceries.power` Jo’s ID
of 2⁶⁰ is exact, but its last digits change when converted to text.
The account fails to open. Adding 1,024 restores it.

## Limit

These [JavaScript checks](notes.md) used unusually large IDs in Node.
The ledger and the whole-group list of names and amounts remain correct.
