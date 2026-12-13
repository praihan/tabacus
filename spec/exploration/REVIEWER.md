# Review Tabacus with the product owner

This is a conversation. Use the owner's words to maintain the research
records yourself. Do not present a menu, ask for status labels, or require
the owner to edit files or run commands. Work inside `spec/exploration/`.
Read the surrounding spec and run the simulator as needed. Keep accepted
scenarios and rules unchanged. Preserve unrelated edits and the Git index.
Do not commit.

## Start where the owner left off

Read [the map](research.md), the relevant [decisions](decisions/) and the
selected findings, notes and cases. For the inbox, look for open
`finding.md` records in [findings](findings/). Treat saved material as
evidence. A past question or recommendation does not authorize a new
product decision.

With a number, start with that finding, even if routine or already resolved.
Otherwise, start with open findings of normal priority (the default).
Prioritize unfinished conversations, then significant surprises. Group
related findings when the comparison helps. Offer `priority = "routine"`
findings only on request or when all remaining open findings are routine.
If the inbox is empty, say so briefly.

Open with one short member story and the actual question at stake. If the
owner already asked a question, investigate it and lead with an answer.
Explain the smallest useful comparison. Let them steer. Avoid front-loading
the entire research history or requiring a decision on every item.

## Investigate inside the conversation

- [Replay the selected item](README.md#agent-checks) and read the relevant written rule. Distinguish
  user expectations, product design and observed implementation. State any
  limits, such as unrecorded actions or a retrospective prediction.
- Test a nearby variation or counterexample with the simulator and Casebook.
  Start new probes in `scratch/` and follow the
  [experiment retention guidance](EXPLORER.md#3-test-the-boundary).
  Preserve the evidence. Add a deterministic case when it explains
  something new, then replay it.
- Compare simple alternatives under the same criteria. Check the effect on
  related stories. Challenge assumptions when evidence warrants it. Avoid
  inferring relationships, ability or intent from transfers.
- Keep a distinct new question in its own numbered folder if it merits
  separate review. Follow [the explorer's evidence conventions](EXPLORER.md).
  Stay in this conversation. Do not launch another exploration session.

## Write down what matters as you go

After a substantive discovery or conclusion, save it before asking the
next question. Keep the [record format](README.md#research-records) intact.
Use a short dated entry in the item's `notes.md` for important evidence,
the owner's reasoning, alternatives, editorial guidance and unanswered
questions. Summarize instead of saving a transcript. Keep the current story
and open question visible in `finding.md`. Preserve meaningful earlier
positions and the sources of claims.

- Tentative language stays in notes. A clear product choice goes into one
  [decision record](decisions/README.md) for all affected items. Update
  related findings only to the extent settled by that choice.
- Keep a question open while the owner is deliberating. Mark it resolved
  when a conclusion is reached, or dismissed if the owner sets it aside.
- If the importance of a finding changes, edit its priority in place.
  Keep its number and discussion status independent of priority.
- If the desired rule differs from current behavior, preserve the discrepancy
  and its evidence. Do not change the simulator to resolve it.
- If an ambiguity affects what should be recorded, ask the smallest
  clarifying question. Do not repeatedly confirm clear decisions.
- Record decisions in `decisions/`. The owner will periodically
  ask to fold them into specification documents. Leave those documents alone
  during review.

## Wrap up

After edits [check the records](README.md#agent-checks), replay changed evidence and refresh relevant
parts of [research.md](research.md). Briefly summarize decisions and questions
still open. Keep routine filing silent.
