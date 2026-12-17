/**
 * A bookmark can recover at a nearby stop. An authored claim must open its
 * exact case, attempt and member, even if the normal fallback looks valid.
 */
function chapterView(evidence, at) {
  if (!at?.member || !Number.isInteger(at.position) || at.position < 1) return null;
  const view = openReplay(evidence, at);
  const initial = view.stops[0].state;
  if (view.story.case_id !== at.story || view.group.key !== at.group || initial.name !== at.circle
    || view.position !== at.position || view.id !== at.member.id
    || initial.members[view.id] !== at.member.name) return null;
  return view;
}

function chapterBookmark(saved, version, count) {
  const state = saved?.privateContent;
  if (state?.version !== version || !Number.isInteger(state.index)
    || state.index < 0 || state.index >= count) return { index: 0, replay: null };
  return state;
}

/** Resolve the bill in both recorded snapshots. A new expense has no prior value. */
function receiptBills(evidence, page, stop) {
  const reference = chapterView(evidence, page.reference);
  if (!reference || page.reference.group !== page.at.group
    || page.reference.circle !== page.at.circle) return null;
  function bill(state) {
    if (!Object.hasOwn(state.expenses, page.expense)) return null;
    const { charge, paid_by } = state.expenses[page.expense];
    return { charge, paid_by, names: state.members };
  }
  const receipt = bill(reference.stops[reference.position].state);
  const current = bill(stop.state);
  return receipt && current ? { receipt, current, previous: bill(stop.before) } : null;
}

/** A lone payer can stay the same when the total changes. For several, show contributions. */
function samePayers(a, b) {
  const ids = Object.keys(a.paid_by);
  return ids.length === Object.keys(b.paid_by).length && ids.every(id =>
    Object.hasOwn(b.paid_by, id) && a.names[id] === b.names[id]
    && (ids.length === 1 || a.paid_by[id] === b.paid_by[id])
  );
}

function receiptScene({ receipt, current, previous }, state) {
  function payer(bill) {
    const ids = Object.keys(bill.paid_by);
    return ids.length === 1 ? bill.names[ids[0]] : payerLabel(bill.paid_by, bill.names);
  }
  function field(label, text, prior, differs) {
    const value = element("strong", "bill-value");
    if (prior != null) {
      value.append(element("span", "bill-hint", "Previously "), element("del", "", prior),
        element("span", "bill-hint", ", now "));
    }
    const now = element("span", differs ? "mismatch" : "", text);
    if (differs) now.append(element("span", "bill-hint", " (differs from receipt)"));
    value.append(now);
    return element("div", "bill-field", element("span", "", label), value);
  }
  function sheet(title, style, bill, before) {
    return element("div", style, element("h3", "caps", title),
      field("Paid by", payer(bill), before && !samePayers(before, bill) ? payer(before) : null,
        !samePayers(bill, receipt)),
      field("Total", money(bill.charge), before && before.charge !== bill.charge ? money(before.charge) : null,
        bill.charge !== receipt.charge),
    );
  }
  const sheets = element("div", "bill-pair",
    sheet("Receipt", "bill-paper", receipt),
    sheet("In Tabacus", "bill-entry", current, previous),
  );
  const plan = state.suggestions.map(t => `${t.sender.name} → ${t.recipient.name} ${money(t.amount)}`);
  return element("div", "bill-scene", sheets, element("div", "bill-plan",
    plan.length ? "Suggested  ·  " + plan.join("  ·  ") : "No payments suggested"));
}

/** Align suggestions by sender. A plan can split, combine or drop a sender's transfers. */
function suggestionsBySender({ before, state }) {
  const rows = new Map();
  function collect(suggestions, column) {
    for (const transfer of suggestions) {
      const { sender } = transfer;
      if (!rows.has(sender.id)) rows.set(sender.id, { sender, before: [], now: [] });
      rows.get(sender.id)[column].push(transfer);
    }
  }
  collect(before.suggestions, "before");
  collect(state.suggestions, "now");
  return Array.from(rows.values());
}

function planChange(stop) {
  const rows = suggestionsBySender(stop);
  if (!rows.length) return suggestedRoutes(stop.state, "Before and now");

  function destinations(transfers) {
    if (!transfers.length) return element("td", "muted", "None");
    return element("td", "", ...transfers.map(({ recipient, amount }) =>
      element("div", "destination", person(recipient.name, recipient.id),
        element("strong", "", money(amount)))
    ));
  }
  const headers = ["Sender", "Before", "Now"].map(label => element("th", "", label));
  const body = rows.map(({ sender, before, now }) => element("tr", "",
    element("th", "", person(sender.name, sender.id)), destinations(before), destinations(now)
  ));
  return element("table", "plan-change",
    element("caption", "caps", "Suggested payments"),
    element("thead", "", element("tr", "", ...headers)),
    element("tbody", "", ...body),
  );
}

function chapterEvidence(evidence, page, stop, member) {
  switch (page.visual) {
    case "account": return accountComparison(stop, member);
    case "plan": return suggestedRoutes(stop.state, "Suggested payments");
    case "plan-change": return planChange(stop);
    case "members": return element("div", "entries", ...members(stop.state, member));
    case "payments": {
      const records = payments(stop.state, "");
      if (!records.length) records.push(element("p", "muted", "No payments recorded"));
      const balances = Object.entries(stop.state.members).map(([id, name]) =>
        element("div", "", name, element("strong", "", balanceLabel(stop.state.balances[id])))
      );
      return element("div", "", element("div", "entries", ...records),
        element("div", "chapter-balances", ...balances));
    }
    case "receipt": {
      const bills = receiptBills(evidence, page, stop);
      return bills && receiptScene(bills, stop.state);
    }
    default: return null;
  }
}

/** Keep the originating chapter independent of the replay controller's cursor. */
function mountChapters(root, evidence, inspect) {
  const find = id => root.querySelector("#" + id);
  const { pages, headline } = evidence.narrative;
  const version = find("reader").dataset.version;
  const shell = root.querySelector(".shell");
  const tabs = find("chapters");
  const count = pages.filter(page => page.kind === "chapter").length;
  let index;
  let origin;

  function save(replay = null) {
    if (!window.openai?.setWidgetState) return;
    window.openai.setWidgetState({
      modelContent: {
        source: evidence.source, chapter: origin ? pages[index].label : null,
        at: origin, replay: replay?.modelContent ?? null,
      },
      privateContent: { version, index, replay: replay?.privateContent ?? null },
    }).catch(() => {});
  }

  function showReplay(show) {
    find("chapter-page").hidden = show;
    find("inspecting").hidden = !show || !origin;
    shell.hidden = !show;
  }

  function display(number) {
    index = number;
    const page = pages[index];
    const { at } = page;
    const destination = chapterView(evidence, at);
    const stop = destination?.stops[at.position];
    const illustration = stop && chapterEvidence(evidence, page, stop, destination.id);
    origin = illustration ? at : null;
    const error = find("chapter-error");
    error.hidden = Boolean(illustration);
    if (!illustration) {
      error.textContent = "This chapter no longer matches the recorded event. Showing the full replay.";
      showReplay(true);
      return;
    }

    for (const [i, tab] of Array.from(tabs.children).entries()) {
      if (i === index) tab.setAttribute("aria-current", "step");
      else tab.removeAttribute("aria-current");
      tab.classList.toggle("past", i < index);
    }
    const section = page.kind === "chapter" ? "Chapter " + (index + 1) + " of " + count
      : page.kind === "comparison" ? "Comparison" : "Storyteller’s assessment";
    find("chapter-label").textContent = section + "  ·  " + at.member.name;
    find("chapter-title").textContent = page.title;
    find("narration").textContent = page.narration;
    find("chapter-event").replaceChildren(
      element("span", "", "Event " + at.position), element("strong", "", eventTitle(stop)),
    );
    find("chapter-view").replaceChildren(illustration);
    find("chapter-caption").textContent = page.caption ?? "";
    find("chapter-caption").hidden = !page.caption;
    find("back").disabled = index === 0;
    const next = pages[index + 1];
    find("next").textContent = next ? (next.kind === "chapter" ? "Next" : next.label) + "  →" : "Start over  ↻";
    find("origin").textContent = "From “" + page.label + "”  ·  " + at.member.name + "  ·  Event " + at.position;
    showReplay(false);
  }

  function turn(number) {
    display(number);
    if (origin) save();
    else inspect(openReplay(evidence));
  }

  function restore(saved) {
    const state = chapterBookmark(saved, version, pages.length);
    if (index !== state.index) display(state.index);
    const inspecting = state.replay?.source === evidence.source;
    showReplay(inspecting || !origin);
    if (inspecting) return restoreReplay(evidence, state.replay);
    return origin ? null : openReplay(evidence);
  }

  find("chapter-source").textContent = find("source").textContent;
  find("headline").textContent = headline ?? evidence.title ?? evidence.stories[0].title;
  tabs.replaceChildren(...pages.map((page, i) => {
    const tab = button(page.kind === "chapter" ? "" : "extra");
    if (page.kind === "chapter") tab.append(element("span", "", String(i + 1).padStart(2, "0")));
    tab.append(page.label);
    tab.addEventListener("click", () => turn(i));
    return tab;
  }));
  find("back").addEventListener("click", () => turn(index - 1));
  find("next").addEventListener("click", () => turn((index + 1) % pages.length));
  find("inspect").addEventListener("click", () => {
    showReplay(true);
    // Start fresh on every inspection. The replay will mutate its own cursor.
    inspect(chapterView(evidence, origin));
    find("return").focus();
  });
  find("return").addEventListener("click", () => {
    showReplay(false);
    find("inspect").focus();
    save();
  });

  return {
    get origin() { return origin; },
    restore,
    save,
  };
}
