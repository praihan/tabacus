# Product decisions

Keep one durable product judgment per Markdown file. A judgment can apply
to several findings, or none. Routine coverage details and open questions
belong in the relevant item's notes. Never invent a decision to fill this folder.

Use the next unused filename such as `D001-short-description.md`. The ID
comes from the filename. Use TOML front matter and a descriptive title.
This example only illustrates the format.

```toml
+++
status = "accepted"
areas = ["settlement"]
findings = [1, 2]
folded_into = []
+++
```

After the header, start with a single `#` heading. Explain the decision,
date and scope in plain language. Include why it matters, alternatives and
trade-offs, any counterexample, and what would justify revisiting it.
Link to useful evidence or scenarios. Use the numerical finding references
here as the source of truth. The findings need no matching metadata.

- Record only an explicit or unambiguous product judgment. In-progress
  reasoning stays in the finding's notes.
- If the decision changes, retain the original, mark it `superseded` and
  link the replacement in both records. Never silently rewrite history.
- Accepted decisions with an absent or empty `folded_into` await a spec update.
  When the reviewer asks for a documentation pass, reconcile related decisions,
  flag conflicts, and update the requested documents. Only after integration
  list the actual paths relative to `spec/` in `folded_into`, for example
  `["tabacus-rules-of-engagement.md"]`. Link the section in the prose.
  Leave the list empty while any part is still outstanding.
- Keep the record here after incorporation. Follow the
  [agent checks](../README.md#agent-checks) to verify metadata, referenced
  finding numbers and target documents.
