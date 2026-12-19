# Following a member ID from Casebook to the viewer

## 2026-12-17 · Research · Two ways a member lookup can fail

The [ID declaration](../../../tabacus_rules/ids.py) has no upper bound.
We parsed the original viewer’s evidence template with Python and Node.
Ana's ID was 9007199254740992. Python preserved both IDs. Node's `JSON.parse`
rounded Jo’s 9007199254740993 down to Ana's in numeric fields, including
focus and payment records. Member and balance maps retained distinct
string keys. Jo's control ID 9007199254740994 survived.

For each story, we loaded the scripts in `spec/tabacus_tools/viewer/assets`
at `106e837` in the order in `scripts.json` and called `openReplay` with the
case ID. We used the selected stop for `accountFacts` and the last stop for
`memberBreakdown` and `payments`, passing each member’s string key in turn.
We used a minimal document stand-in to inspect the generated text in Node.

| Check | Adjacent | Two apart |
| --- | --- | --- |
| Opening member | Ana | Jo |
| Ana’s suggested payments to Maya | $40 and $60 | $40 |
| Jo’s suggested payment to Maya | None | $60 |
| Ana’s recorded amount sent | $60 | $0 |
| Jo’s recorded amount sent | $0 | $60 |
| Whose filtered payment list shows “Jo paid Maya” among the buyers | Ana | Jo |

Names travel with transfers, so both whole-group lists look right.

### A single exact ID can change spelling

With Maya and Ana numbered 1 and 2, we passed `groceries.power` and
`groceries.nearby` separately to the original controller in `viewer.js`.

| Jo’s ID in the member map | Numeric focus converted to text | Opening result |
| --- | --- | --- |
| 1152921504606846976 | 1152921504606847000 | No such member |
| 1152921504606848000 | 1152921504606848000 | Jo owes $60 to Maya |

For each ID string, `BigInt(Number(id)) === BigInt(id)` was true.
Both integers are exactly representable. The problem is the
decimal spelling chosen by `String` after the JSON number is read.
The original key in the balance and member maps stays unchanged.

In the first case, `openReplay` selected the missing key.
`mountViewer` reached `renderMember`, which passed an undefined
name to `person` in `views.js`.
Calling `Array.from` there raised a TypeError. The control drew
“You owe $60.00” and “Pay Maya $60”.

### Scope of the separate display check

Across 40 accepted and 202 research stories (259 timelines, 1,473 stops,
6,732 member views) only these two examples differed. We compared opening
focus, names, balances, contributions, payments, filtered counts and
suggested routes by original member key even when the default failed.
The separate mounting check exposed the exception. This did not test
browser layout, interaction or check labels.
