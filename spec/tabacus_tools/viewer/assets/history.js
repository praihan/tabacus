/**
 * An expense receipt uses the snapshot at entry, not the one at the cursor.
 * A rejected correction might name an existing expense. In that case the
 * new amount and payers are only a proposal, never a replacement allocation.
 */
function expenseReceipt(stop, action, names) {
  const id = action.expense.id;
  const rows = [row(readable(id), money(action.amount))];
  const previous = Object.hasOwn(stop.before.expenses, id) ? stop.before.expenses[id] : null;
  if (previous) rows.push(row("Previous charge", money(previous.charge)));
  if (!applied(stop.event)) {
    if (action.paid_by) rows.push(row("Proposed payer", payerLabel(action.paid_by, names)));
    if (action.split) rows.push(row("Proposed split", splitLabel(action.split, names)));
    if (action.on) rows.push(row("Bill date", dayLabel(action.on)));
    return rows;
  }
  const expense = stop.state.expenses[id];
  rows.push(allocation(expense, names), row("Bill date", dayLabel(expense.day)));
  rows.push(row("Split at entry", splitLabel(expense.split, names)));
  return rows;
}

function termsReceipt(stop, action, names) {
  const earlier = stop.before.definitions.find(d => sameDefinition(d.definition, action.definition));
  const rows = [element("strong", "", definitionLabel(action.definition))];
  if (earlier) {
    rows.push(element("div", "", "Original agreement", proportions(earlier.weights, names, true)));
  }
  const label = !applied(stop.event) ? "Attempted change" : earlier ? "Corrected agreement" : "Agreement";
  rows.push(element("div", "", label, proportions(action.weights, names, true)));
  rows.push(row("Weights", splitLabel(action.weights, names)));
  const day = action.on ?? earlier?.on;
  if (day) rows.push(row("Effective from", dayLabel(day)));
  return rows;
}

function receipt(stop, position) {
  const { event, state } = stop;
  const { action, recorder, at } = recordedAction(event);
  const names = { ...event.participants, ...state.members };
  const body = element("div", "receipt");
  body.id = `receipt-${position}`;
  if (action.kind === "Pay") {
    body.append(row("Payment", money(action.amount)), paymentRoute(action),
      row(applied(event) ? "Money sent" : "Payment date", dayLabel(action.on)));
  } else if (action.expense) {
    body.append(...expenseReceipt(stop, action, names));
  } else {
    body.append(...termsReceipt(stop, action, names));
  }
  if (!applied(event)) body.append(element("div", "reject", unchangedMessage(event)));
  const verb = applied(event) ? "Recorded" : "Tried";
  body.append(element("div", "date", row(`${verb} by ${recorder.name}`, `${recordedAt(at)} UTC`)));
  return body;
}

function eventMeta(stop, focus, showYear) {
  const { event } = stop;
  const { action, at } = recordedAction(event);
  const meta = element("span", "meta", recordedAt(at, showYear));
  if (applied(event)) {
    const labels = {
      Charge: "Expense",
      DefineTerms: "Agreement",
      CorrectTerms: "Correction",
      CorrectCharge: "Correction",
    };
    const kind = action.kind === "Pay" ? `Paid ${dayLabel(action.on)}` : labels[action.kind];
    meta.append(element("span", "", kind));
  } else {
    const status = event.observation.kind === "Rejected" ? "Rejected" : "Trial only";
    meta.append(element("span", "reject", status));
  }
  if (event.location.phase === "fixture") meta.append(element("span", "", "Setup"));
  if (focus) meta.append(element("span", "focus-tag", "Review focus"));
  else if (event.commentary) meta.append(element("span", "", "Casebook note"));
  if (stop.checks.some(check => !check.passed)) meta.append(element("span", "reject", "Failed check"));
  meta.append(element("span", "later", "Later"));
  return meta;
}

/**
 * Keep the event button and its Details button as siblings. Opening an
 * earlier receipt must neither navigate the ledger nor move keyboard focus.
 */
function historyRow(stop, position, focus, showYear) {
  const title = eventTitle(stop);
  const label = element("span", "", element("span", "action", title));
  const jump = button("event", element("span", "number", String(position)), label);
  jump.dataset.position = String(position);
  if (!stop.event) {
    jump.classList.add("start");
    return jump;
  }

  label.append(eventMeta(stop, focus, showYear));
  const details = receipt(stop, position);
  const toggle = button("show-detail");
  toggle.setAttribute("aria-controls", details.id);
  toggle.setAttribute("aria-label", `Details for ${title}`);
  toggle.dataset.receipt = String(position);
  return element("div", "moment", jump, toggle, details);
}

function updateHistory(history, position, disclosed) {
  for (const jump of history.querySelectorAll("[data-position]")) {
    const index = Number(jump.dataset.position);
    jump.setAttribute("aria-pressed", String(index === position));
    jump.classList.toggle("future", index > position);
    const later = jump.querySelector(".later");
    if (later) later.hidden = index <= position;
  }
  for (const toggle of history.querySelectorAll("[data-receipt]")) {
    const expanded = disclosed.has(Number(toggle.dataset.receipt));
    toggle.textContent = expanded ? "Details −" : "Details +";
    toggle.setAttribute("aria-expanded", String(expanded));
    toggle.nextElementSibling.hidden = !expanded;
  }
}
