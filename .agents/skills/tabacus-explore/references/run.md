# Checkpoint recipe

Run short Python drivers from `spec/` using `.venv/Scripts/python.exe` on
Windows, `.venv/bin/python` on POSIX or `uv run --locked python`. Keep one
writer per checkout. Choose a unique lowercase session slug and read the
revision with `git rev-parse HEAD`. Record local changes relevant to the run.

```python
from subprocess import check_output

from tabacus_tools import catalog, report, research, session

revision = check_output(["git", "rev-parse", "HEAD"], text=True).strip()
s = session.start("dec13-bills", topic="bill edits", revision=revision, minutes=480)
print(research.read_index().brief())
stories = catalog.accepted()
print("\n".join(f"{key} | {case.title}" for key, case in stories.items()))
baseline = catalog.verify()
print(baseline.issues)
```

Omit `minutes` for an untimed pass. Keep baseline issues in the run folder
if present. Reopen with `s = session.resume("dec13-bills")` in later drivers.
For “last unfinished”, call `session.resume()`. If `s.finished`, return
`report.text(s.finish())` immediately. Otherwise read `s.pending`, `s.attempts`
and `s.remaining`. Compare the recorded revision and current working files.
Refresh accepted declarations and affected checks after changes.

## One attempt

```python
s.begin("Can a saved payment survive an edit?", bound="One receipt, two totals")
s.checkpoint("First total checked. Next try $48.")  # for longer work
```

`begin` uses `s.next_goal` unless given `goal="rules"`, `"member"` or
`"coverage"`. Use an override for a focused request. Pick one outcome.

| Outcome | How to save |
| --- | --- |
| Distinct finding | Call `s.prepare("short-slug")`. Write the complete folder it returns under the local run. Then `s.complete("new", "What changed and why")` publishes it. |
| Material extension | Call `s.prepare(8)` before editing 008 in place. Use `s.complete("extended", "New boundary or replay ID")`. |
| No publication | Call `s.complete("duplicate", "Same consequence as 008")` or choose `negative`, `empty`, `blocked`, `partial` or `failed` with concrete evidence. |

If interrupted, keep the same attempt. Compare its saved target with the
files. Call `prepare` again with the same slug or number. It returns the
published folder if the rename already happened. Check for existing cases
and notes before editing. Complete once. On a numbering collision preserve
the draft, reconcile it against the index and never overwrite another item.
A changed published finding needs the corresponding publication outcome
even if it contains a failing expectation.

## Prediction

For a promising member question where expectations matter and delegation is
available and permitted, ask one fresh agent without inherited context.
Give only the household story, hiding the app’s instructions, proposed answer
and rules. Ask it to use no tools and say what each person expects to pay or
receive, which records to keep and where it is uncertain. Save the prediction
before replay. Otherwise record the author’s prior expectation, or label an
informed reading retrospective. Skip this for purely mechanical checks.

## Close

Keep searches bounded by the remaining time. Stop launching work early
enough to verify. If time expires mid-probe, checkpoint the completed range
and close that attempt as partial. Report unverified work explicitly.
`s.finish(highlights=[8, 10], boundary="…")` accepts at most three changed
numbers in editorial order. Omit `highlights` for normal priority then
number. With no changed finding supply a specific boundary and limitation.
The helper checks every open item, replays changed evidence twice and writes
one `digest.json`. For an authoring error that prevents verification, keep
the checkpoint and report the precise blocker. Resume after correcting it.
