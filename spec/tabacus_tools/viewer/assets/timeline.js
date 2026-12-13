/**
 * Build a Circle's history in execution order, even when timestamps tie.
 * Only attempts create stops. Checks attach to the most recent stop in
 * their Circle, including the empty ledger before any edit.
 *
 * Casebook can accept an edit during a rejection check without committing
 * it. The indices, never the observation's wording, determine what changed.
 */
function timeline(story, group) {
  let index = group.state;
  const initial = story.states[index];
  const stops = [{ before: initial, state: initial, event: null, checks: [] }];

  for (const step of story.steps) {
    if (step.location.group_key !== group.key) continue;
    const comparison = step.observation.kind === "Comparison";
    const trial = step.step.kind === "Rejects";
    if (step.before !== index || !Number.isInteger(step.after) || !story.states[step.after]) {
      throw new Error("The next step does not follow this Circle’s ledger.");
    }
    if ((comparison || trial || !step.passed) && step.before !== step.after) {
      throw new Error("A check or failed action cannot commit an edit.");
    }
    if (!comparison) {
      const before = story.states[index];
      index = step.after;
      stops.push({ before, state: story.states[index], event: step, checks: [] });
    }
    if (comparison || trial || !step.passed) stops.at(-1).checks.push(step);
  }
  const final = story.final.find(item => item.key === group.key);
  if (final?.state !== index) throw new Error("The final ledger does not match the last event.");
  return stops;
}

/**
 * Match two authored points of interest even when setup takes more steps
 * in one case. Elsewhere follow the ending or keep the local event number.
 */
function correspondingPosition(position, oldStops, newStops, oldFocus, newFocus) {
  if (position === oldFocus?.event && newFocus) return newFocus.event;
  if (position === 0) return 0;
  const last = newStops.length - 1;
  return position === oldStops.length - 1 ? last : Math.min(position, last);
}

const currency = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
const wholeDollars = new Intl.NumberFormat("en-US", {
  style: "currency", currency: "USD", maximumFractionDigits: 0,
});

function money(cents, fixed = false) {
  if (!Number.isSafeInteger(cents)) throw new Error("Expected an exact number of cents.");
  const format = fixed || cents % 100 ? currency : wholeDollars;
  return format.format(cents / 100);
}

function balanceLabel(cents) {
  if (cents === 0) return "Settled";
  return cents < 0 ? `Owes ${money(-cents)}` : `Collects ${money(cents)}`;
}

// Calendar days must never move when a viewer opens the replay abroad.
function dayLabel(day, year = true) {
  const date = new Date(day.slice(0, 10) + "T00:00:00Z");
  return date.toLocaleDateString("en-US", {
    month: "short", day: "numeric", year: year ? "numeric" : undefined, timeZone: "UTC",
  });
}

function recordedAt(instant, year = true) {
  const time = instant.slice(11).replace("+00:00", "").replace(/:00$/, "");
  return `${dayLabel(instant, year)} · ${time}`;
}

function words(id) {
  return id.replace(/[-_]+/g, " ");
}

function readable(id) {
  const text = words(id);
  return text.charAt(0).toUpperCase() + text.slice(1);
}

function recordedAction(event) {
  return event.observation.edit ?? event.step.attempt ?? event.step;
}

function applied(event) {
  return event.passed && event.observation.kind === "Accepted" && event.before !== event.after;
}

function definitionLabel(definition) {
  return `${readable(definition.split_id)} · ${definition.id}`;
}

function sameDefinition(left, right) {
  return left.split_id === right.split_id && left.id === right.id;
}

/** Name the payer from the contributions, which can differ from the recorder. */
function actionTitle({ action, recorder }, names, effectiveDay) {
  const { amount, definition, expense } = action;
  switch (action.kind) {
    case "Pay":
      return `${action.sender.name} paid ${action.recipient.name} ${money(amount)}`;
    case "Charge": {
      const payer = action.paid_by;
      const people = payer.kind === "Member" ? payer.name
        : Object.keys(payer).map(id => names[id] ?? `Member ${id}`).join(" and ");
      return `${people} paid ${money(amount)} for ${readable(expense.id)}`;
    }
    case "CorrectCharge":
      return `${recorder.name} corrected ${readable(expense.id)} to ${money(amount)}`;
    case "DefineTerms":
      return `${recorder.name} set the ${words(definition.split_id)} split from ${dayLabel(action.on, false)}`;
    case "CorrectTerms": {
      const equal = new Set(Object.values(action.weights)).size === 1;
      const change = equal && Object.keys(action.weights).length > 1 ? " to equal shares" : "";
      const name = effectiveDay
        ? `the ${dayLabel(effectiveDay, false)} ${words(definition.split_id)} split`
        : definition.id;
      return `${recorder.name} corrected ${name}${change}`;
    }
    default:
      throw new Error(`Unknown Casebook action ${action.kind}`);
  }
}

/** Failed attempts must never read as though the proposed payment or edit happened. */
function eventTitle({ event, state }) {
  if (!event) return "Starting balances";
  const edit = recordedAction(event);
  const { action, recorder } = edit;
  const prior = action.definition
    && state.definitions.find(d => sameDefinition(d.definition, action.definition));
  if (applied(event)) return actionTitle(edit, state.members, prior?.on);
  if (action.kind === "Pay") {
    const route = `from ${action.sender.name} to ${action.recipient.name}`;
    return `${recorder.name} tried to record ${money(action.amount)} ${route}`;
  }
  if (action.expense) {
    return `${recorder.name} tried to enter ${money(action.amount)} for ${readable(action.expense.id)}`;
  }
  const effective = prior ? `${dayLabel(prior.on, false)} ` : "";
  return `${recorder.name} tried to set the ${effective}${words(action.definition.split_id)} split`;
}

function involves(transfer, memberId) {
  return !memberId || String(transfer.sender.id) === memberId || String(transfer.recipient.id) === memberId;
}

/**
 * Only add up recorded lines for display. The balance, actual expense shares
 * and suggested transfers always come straight from the selected snapshot.
 */
function memberBreakdown(state, memberId) {
  const totals = { contributed: 0, share: 0, sent: 0, received: 0 };
  for (const expense of Object.values(state.expenses)) {
    totals.contributed += expense.paid_by[memberId] ?? 0;
    totals.share += expense.shares[memberId] ?? 0;
  }
  for (const payment of Object.values(state.payments)) {
    if (String(payment.sender.id) === memberId) totals.sent += payment.amount;
    if (String(payment.recipient.id) === memberId) totals.received += payment.amount;
  }
  return totals;
}
