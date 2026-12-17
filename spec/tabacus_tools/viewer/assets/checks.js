/**
 * Render both sides of a Casebook comparison with the same vocabulary.
 * In particular, a missing record, an unnamed split and zero dollars are
 * three different facts. Pass/fail always comes from the runner.
 */
function comparisonText(check, value, names) {
  if (value?.kind === "Missing") return `No record for ${value.subject}`;
  const member = id => names[id] ?? `Member ${id}`;
  const amounts = format => Object.entries(value)
    .map(([id, amount]) => `${member(id)} · ${format(amount)}`)
    .join(", ") || "None";

  switch (check.kind) {
    case "BalanceEquals":
      return `${check.member.name} · ${balanceLabel(value)}`;
    case "BalancesEqual":
    case "EveryoneSettled":
      return amounts(balanceLabel);
    case "SharesEqual":
      return `${readable(check.expense.id)} shares · ${amounts(money)}`;
    case "ContributionsEqual":
      return `${readable(check.expense.id)} paid by · ${amounts(money)}`;
    case "UsesDefinition":
      return `${readable(check.expense.id)} uses ${value ? definitionLabel(value) : "a one-off split"}`;
    case "PaymentCountEquals":
    case "PaymentTotalEquals": {
      const count = check.kind === "PaymentCountEquals";
      let label = count ? "Payment count" : "Gross payment total";
      if (check.sender) label += ` from ${check.sender.name}`;
      if (check.recipient) label += ` to ${check.recipient.name}`;
      if (check.after) label += ` after “${check.after.id}”`;
      return `${label} · ${count ? value : money(value)}`;
    }
    case "PaymentAmount":
      return `${readable(check.payment.id)} · ${money(value)}`;
    case "PaymentDate":
      return `${readable(check.payment.id)} paid on ${dayLabel(value)}`;
    case "PaymentRecorder":
      return `${readable(check.payment.id)} recorded by ${value.name}`;
    case "PaymentRecording":
      return `${readable(check.payment.id)} recorded by ${value.member.name} on ${recordedAt(value.at)} UTC`;
    case "SuggestionsEqual":
      return value.map(t => `${t.sender.name} pays ${t.recipient.name} ${money(t.amount)}`)
        .join(" · ") || "No payments suggested";
    case "EditCountEquals":
      return `${value} accepted ${value === 1 ? "entry" : "entries"}`;
    case "HistoryEquals":
      return value.map((entry, i) => historyFact(entry, i + 1, names)).join(" • ") || "No accepted entries";
    default:
      throw new Error(`Unknown Casebook check ${check.kind}`);
  }
}

/** Include identifiers, exact weights and recording time when histories disagree. */
function historyFact(entry, number, names) {
  const edit = entry.edit ?? entry;
  const { action, recorder, at } = edit;
  const facts = [`${number}. ${actionTitle(edit, names)}`];
  const weights = action.weights ?? action.split;
  if (action.id) facts.push(action.id);
  if (action.expense) facts.push(action.expense.id);
  if (action.definition) facts.push(definitionLabel(action.definition));
  if (action.on) facts.push(dayLabel(action.on));
  if (action.paid_by) facts.push(`Paid by ${payerLabel(action.paid_by, names)}`);
  if (weights) facts.push(splitLabel(weights, names));
  facts.push(`Recorded by ${recorder.name} on ${recordedAt(at)} UTC`);
  if (entry.reason) facts.push(`Invalid edit · ${entry.reason}`);
  return facts.join(" · ");
}

function checkText(result, members) {
  const { step, observation, passed } = result;
  if (observation.kind === "Comparison") {
    const names = { ...result.participants, ...members };
    const describe = value => comparisonText(step, value, names);
    if (passed && step.kind === "HistoryEquals") {
      return [`Accepted history matches in order (${observation.actual.length} entries).`];
    }
    if (passed && step.kind === "EveryoneSettled") return ["Everyone is settled."];
    if (passed) return [describe(observation.actual)];
    return [`Expected · ${describe(observation.expected)}`, `Observed · ${describe(observation.actual)}`];
  }

  if (passed) return [`Rejected as expected · ${observation.reason}`];
  const expected = step.kind === "Rejects" ? `Rejection · ${step.because}` : "Acceptance";
  const observed = observation.kind === "Accepted"
    ? "Accepted during the trial. No edit was committed."
    : `Rejection · ${observation.reason}`;
  return [`Expected · ${expected}`, `Observed · ${observed}`];
}

function renderChecks(container, story, stop, position) {
  const rows = stop.checks.map(check => {
    const { phase, number, story_id: origin } = check.location;
    const label = check.passed ? element("span", "pass", "✓ Passed") : element("span", "reject", "Failed");
    const source = phase === "fixture" ? `Setup · ${origin}` : "Scenario";
    const lines = checkText(check, stop.state.members).map(line => element("div", "", line));
    return element("div", "check", element("div", "muted", label, `${source} · step ${number}`), ...lines);
  });
  const title = position ? `Event ${position}` : "Starting balances";
  container.replaceChildren(
    element("strong", "", `Casebook checks · ${title}`),
    ...rows,
    element("div", "muted", story.title, element("div", "", story.story_id)),
  );
}
