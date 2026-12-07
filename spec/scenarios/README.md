# Writing a Casebook scenario

Give each scenario one question a member might ask. Before adding an edge
case, ask “What plausible mistake would this example catch?” Choose people,
amounts, or dates that make the answer visible.

## Name the rule

Keep related cases together in `scenarios/<area>/test_<rule_family>.py`.
Start the module with a short docstring explaining the rule family. Give
each `case_*` generator a stable ID that names its behavior, such as
`expenses.charge_corrections.sole_payer_covers_increase`.

The first line of the case docstring is its title. Write a sentence that
makes sense in a list of cases. After a blank line, add a short description
when the choice of example needs explaining.

## Tell the story

Keep the deciding facts in view. When a shared fixture supplies the
starting history, open with an expectation that shows the fact the reader
needs, such as `yield expect(jo).owes(dollars(400))`.

Yield each action or `expect(...)` separately. Put checks immediately after
the action they explain. Keep a rejection and successful retry together
when the difference between them demonstrates the rule. Give an independent
behavior its own case.

Use `weights={jo: 2, maya: 1}` to define or correct how a named split divides
an expense. Use `has_shares({jo: dollars(60), maya: dollars(30)})` to check
what that agreement assigns each member on a $90 expense.

Use `day("2026-09-29")` for a calendar date and `instant("2026-10-01 17:00Z")`
for a recording time. Include the offset. Give the two values local names when
the difference between the event date and the recording time matters to the story.
