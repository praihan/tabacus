/**
 * DOM primitives shared by receipts and the member ledger. Story strings
 * become text nodes, even when an expense ID looks like a piece of HTML.
 */
function element(tag, className = "", ...children) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.append(...children);
  return node;
}

function button(className, ...children) {
  const node = element("button", className, ...children);
  node.type = "button";
  return node;
}

function row(label, value) {
  return element("div", "across", element("span", "", label), element("span", "", value));
}

function person(name, id) {
  const color = Math.abs(Number(id)) % 4;
  const initial = element("span", `avatar a${color}`, Array.from(name)[0]?.toUpperCase() ?? "");
  initial.setAttribute("aria-hidden", "true");
  return element("span", "together", initial, name);
}

function payerLabel(payers, names) {
  if (payers.kind === "Member") return payers.name;
  return Object.entries(payers)
    .map(([id, amount]) => `${names[id] ?? id} ${money(amount)}`)
    .join(", ");
}

function splitLabel(split, names) {
  if (split.kind === "DatedDefinition") return definitionLabel(split);
  if (split.kind === "NamedSplit") return readable(split.id);
  return Object.entries(split).map(([id, weight]) => `${names[id] ?? id} × ${weight}`).join(" · ");
}

/**
 * Draw proportions only for nonnegative values with a positive total.
 * Negative and all-zero attempts still get exact labels. A rounded
 * percentage is a visual aid only, the receipt also shows raw weights.
 */
function proportions(values, names, weights = false) {
  const total = Object.values(values).reduce((sum, n) => sum + n, 0);
  const drawable = total > 0 && Object.values(values).every(n => n >= 0);
  const chart = element("span", "share-bar");
  chart.setAttribute("aria-hidden", "true");
  chart.hidden = !drawable;
  const legend = element("span", "planline");
  for (const [id, amount] of Object.entries(values)) {
    const color = `series-${Math.abs(Number(id)) % 4}`;
    if (drawable && amount > 0) {
      const part = element("span", color);
      part.style.flexGrow = String(amount);
      chart.append(part);
    }
    const percent = drawable
      ? (amount / total).toLocaleString("en-US", { style: "percent", maximumFractionDigits: 1 })
      : `× ${amount}`;
    const value = weights ? percent : money(amount);
    legend.append(element("span", `key ${color}`, `${names[id] ?? id} ${value}`));
  }
  return element("span", "ratio", chart, legend);
}

/** A payer need not owe a share, and a participant need not have paid. */
function allocation(expense, names) {
  const { paid_by: paid, shares } = expense;
  const ids = new Set([...Object.keys(shares), ...Object.keys(paid)]);
  const heading = ["Member", "Paid", "Share"].map(label => element("th", "", label));
  const rows = Array.from(ids, id => element("tr", "",
    element("td", "", person(names[id], id)),
    element("td", "", money(paid[id] ?? 0)),
    element("td", "", money(shares[id] ?? 0)),
  ));
  return element("table", "allocation",
    element("thead", "", element("tr", "", ...heading)),
    element("tbody", "", ...rows),
  );
}

function paymentRoute(payment) {
  function party(role, member) {
    return element("div", "transfer-party", element("span", "muted", role), person(member.name, member.id));
  }
  return element("div", "transfer",
    party("From", payment.sender), element("span", "", "→"), party("To", payment.recipient),
  );
}

function record(title, caption, value, details, chart = null) {
  const label = element("span", "", element("strong", "", title), element("span", "muted", caption));
  const heading = element("summary", "", label, element("strong", "", value));
  if (chart) heading.append(element("span", "expense-row", chart));
  return element("details", "", heading, element("div", "item-detail", ...details));
}

function expenses(state, id) {
  const bills = Object.entries(state.expenses).filter(([, bill]) =>
    !id || Object.hasOwn(bill.paid_by, id) || Object.hasOwn(bill.shares, id)
  );
  return bills.map(([key, bill]) => {
    const payers = Object.keys(bill.paid_by).map(key => state.members[key]).join(", ");
    const detail = [
      allocation(bill, state.members),
      row("Split", splitLabel(bill.split, state.members)),
    ];
    if (id) detail.push(row("Your share", money(bill.shares[id] ?? 0)));
    return record(readable(key), `Paid by ${payers} · ${dayLabel(bill.day)}`, money(bill.charge),
      detail, proportions(bill.shares, state.members));
  });
}

function payments(state, id) {
  return Object.entries(state.payments).filter(([, p]) => involves(p, id)).map(([key, payment]) => {
    const { sender, recipient, day, recording, amount } = payment;
    const dates = `Paid ${dayLabel(day)} · Entered ${dayLabel(recording.at)}`;
    return record(`${sender.name} paid ${recipient.name}`, dates, money(amount), [
      paymentRoute(payment),
      row("Payment", readable(key)),
      row(`Recorded by ${recording.member.name}`, `${recordedAt(recording.at)} UTC`),
    ]);
  });
}

function splits(state, id) {
  return state.definitions.filter(entry => !id || Object.hasOwn(entry.weights, id)).map(entry => {
    const { weights, definition, on } = entry;
    const bills = Object.entries(state.expenses)
      .filter(([, bill]) => sameDefinition(bill.split, definition))
      .map(([key]) => readable(key));
    const detail = Object.entries(weights).map(([key, weight]) =>
      row(`${state.members[key]}’s weight`, String(weight))
    );
    detail.push(row("Applies to", bills.join(", ") || "No expenses yet"));
    return record(readable(definition.split_id), `Effective ${dayLabel(on)}`, definition.id,
      detail, proportions(weights, state.members, true));
  });
}

function members(state, selected) {
  return Object.entries(state.members).map(([id, name]) => {
    const totals = memberBreakdown(state, id);
    const facts = [
      row("Paid for expenses", money(totals.contributed)),
      row("Share of expenses", money(totals.share)),
      row("Sent to members", money(totals.sent)),
      row("Received from members", money(totals.received)),
      ...memberPlan(state, id).map(t => row("Suggestion", t.instruction)),
    ];
    return record(person(name, id), selected === id ? "You" : "", balanceLabel(state.balances[id]), facts);
  });
}

const ledgerSections = Object.freeze({ expenses, payments, splits, members });

function metric(label, style, ...values) {
  return element("div", "", element("div", "app-label", label),
    ...values.map(value => element("div", style, value)));
}

/** The group view includes every suggested route, even across unrelated expenses. */
function accountFacts(state, id) {
  if (!id) {
    const total = Object.values(state.expenses).reduce((sum, e) => sum + e.charge, 0);
    const routes = state.suggestions.map(t => `${t.sender.name} → ${t.recipient.name} ${money(t.amount)}`);
    return [
      metric("Group expenses", "app-amount", money(total, true)),
      metric("Suggested payments", "app-recipient", ...(routes.length ? routes : ["None"])),
    ];
  }
  const balance = state.balances[id];
  const label = balance === 0 ? "Your balance" : balance < 0 ? "You owe" : "You can collect";
  const plan = memberPlan(state, id).map(t => t.instruction);
  return [
    metric(label, "app-amount", money(Math.abs(balance), true)),
    metric(plan.length > 1 ? "Suggested payments" : "Suggested payment", "app-recipient",
      ...(plan.length ? plan : ["None"])),
  ];
}
