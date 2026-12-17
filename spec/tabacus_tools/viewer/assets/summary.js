/**
 * Give a recipient switch as much weight as a balance change. Keeping every
 * instruction visible matters when one transfer becomes several smaller ones.
 */
function comparisonCard(label, state, id, showPlan) {
  if (!id) return [element("h3", "", label), element("div", "person", "No members")];
  const title = element("h3", "", `${label} · ${state.members[id]}’s ${showPlan ? "plan" : "balance"}`);
  const balance = state.balances[id];
  const amount = money(Math.abs(balance));
  const plan = memberPlan(state, id);
  if (showPlan) {
    return [title, ...plan.map(t => element("div", "person instruction", t.instruction))];
  }
  const caption = balance === 0 ? "Settled" : balance < 0 ? "Owes" : "Can collect";
  let detail = caption;
  if (plan.length === 1) {
    const { other, sending } = plan[0];
    detail = sending ? `Owed to ${other.name}` : `From ${other.name}`;
  }
  return [title, element("div", "person", amount), element("div", "money", detail)];
}

function suggestedRoutes(state, heading) {
  const routes = state.suggestions.map(({ sender, recipient, amount }) =>
    element("div", "route",
      person(sender.name, sender.id), element("span", "", "→"),
      person(recipient.name, recipient.id), element("strong", "", money(amount)),
    )
  );
  if (!routes.length) routes.push(element("div", "muted", "No payments suggested"));
  return element("div", "pairing", element("h3", "", heading), ...routes);
}

/**
 * Show the ingredients of the selected balance, preserving the difference
 * between a missing expense and a zero share. The bottom row is the actual
 * Casebook balance. No displayed totals feed back into settlement.
 */
function accountComparison({ before, state }, id) {
  const heading = [`${state.members[id]}’s account`, "Before", "Now"];
  const headers = element("tr", "", ...heading.map(text => element("th", "", text)));
  const body = element("tbody");
  function add(label, earlier, current) {
    body.append(element("tr", "",
      element("th", "", label), element("td", "", earlier), element("td", "", current),
    ));
  }
  for (const [key, bill] of Object.entries(state.expenses)) {
    const prior = Object.hasOwn(before.expenses, key) ? before.expenses[key] : null;
    if (!Object.hasOwn(bill.shares, id) && prior?.shares[id] === undefined) continue;
    const earlier = prior?.shares[id];
    const current = bill.shares[id];
    add(`${readable(key)} share`, earlier == null ? "—" : money(earlier), current == null ? "—" : money(current));
  }
  const old = memberBreakdown(before, id);
  const now = memberBreakdown(state, id);
  const totals = { contributed: "Paid for expenses", sent: "Sent to members", received: "Received" };
  for (const [key, label] of Object.entries(totals)) {
    if (old[key] || now[key]) add(label, money(old[key]), money(now[key]));
  }
  add("Balance", balanceLabel(before.balances[id]), balanceLabel(state.balances[id]));
  return element("table", "proof", element("thead", "", headers), body);
}

/** Only explicit editorial notes get a disclosure. The supporting figures always come from the replay. */
function renderInterpretation(find, focus, stop, id, expanded, labels) {
  const note = focus?.interpretation;
  const toggle = find("interpret");
  const panel = find("focus-note");
  toggle.hidden = !note;
  panel.hidden = !note || !expanded;
  toggle.setAttribute("aria-expanded", String(!panel.hidden));
  find("reading").replaceChildren();
  if (!note) return;
  toggle.textContent = expanded ? "AI interpretation −" : `${note.question} · AI interpretation +`;
  if (!expanded) return;

  const { before, state } = stop;
  const evidence = partnersChanged(before, state, id)
    ? element("div", "plans", suggestedRoutes(before, "Before"), suggestedRoutes(state, "Now"))
    : accountComparison(stop, id);
  find("reading").append(
    element("p", "", element("strong", "", note.question + " "), note.explanation),
    evidence,
    element("p", "", note.takeaway),
  );
  const link = find("compare");
  link.hidden = !focus.compare_to;
  if (focus.compare_to) link.textContent = `Compare with “${labels.get(focus.compare_to)}” →`;
}

function renderChange(find, stop, focus, expanded, labels, preferred = "") {
  const { before, state } = stop;
  const id = affectedMember(stop, focus ? String(focus.member_id) : preferred);
  const [headline, detail] = describeChange(stop, id);
  const showPlan = id && partnersChanged(before, state, id);
  find("change").classList.toggle("routine", !focus && !showPlan);
  find("focus-headline").textContent = headline;
  find("focus-effect").textContent = detail;
  const commentary = find("commentary");
  const text = stop.event?.commentary;
  commentary.hidden = !text;
  commentary.replaceChildren();
  if (text) commentary.append(element("strong", "", "Casebook · "), text);
  find("focus-before").replaceChildren(...comparisonCard("Before", before, id, showPlan));
  find("focus-after").replaceChildren(...comparisonCard("Now", state, id, showPlan));
  renderInterpretation(find, focus, stop, id, expanded, labels);
}
