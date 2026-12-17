/**
 * Resolve navigation against the current capture. The host stores small,
 * untrusted bookmarks. Never let a stale index, a reused local member ID or
 * an inherited property choose a case or a renderer.
 */
function openReplay(evidence, choice = {}) {
  // A story ID is local to its finding. Navigation uses the viewer's case ID.
  const { stories } = evidence;
  const story = stories.find(item => item.case_id === choice.story) ?? stories[0];
  const point = story.focus;
  // Casebook stops on the first failed check or action, including during setup.
  const failure = story.passed ? null : story.steps.at(-1);
  const preferred = failure ? failure.location.group_key : point?.group_key;
  const group = story.initial.find(item => item.key === choice.group)
    ?? story.initial.find(item => item.key === preferred)
    ?? story.initial[0];
  const stops = timeline(story, group);
  const guide = !failure && point?.group_key === group.key ? point : null;
  const end = stops.length - 1;
  const start = failure ? end : guide?.event ?? end;
  const position = Number.isInteger(choice.position) && stops[choice.position] ? choice.position : start;
  const defaultId = guide ? String(guide.member_id) : affectedMember(stops[start]);
  const id = restorePerspective(choice, group, stops[0].state, defaultId);

  const section = typeof choice.section === "string" && Object.hasOwn(ledgerSections, choice.section)
    ? choice.section : "expenses";
  const disclosed = Array.isArray(choice.disclosed) ? choice.disclosed : [];
  return {
    story, group, guide, failure, stops, position, id, section,
    expanded: choice.expanded === true && guide?.event === position && Boolean(guide.interpretation),
    disclosed: new Set(disclosed.filter(n => Number.isInteger(n) && n > 0 && n <= end)),
  };
}

/** A local ID may refer to a different person in another Circle or variation. */
function restorePerspective(choice, group, initial, defaultId) {
  if (choice.group !== group.key || choice.circle !== initial.name) return defaultId;
  const member = choice.member;
  if (member === null) return ""; // The user explicitly chose the entire group.
  if (typeof member?.id !== "string" || !Object.hasOwn(initial.members, member.id)) return defaultId;
  return initial.members[member.id] === member.name ? member.id : defaultId;
}

/**
 * Keep the reader's place when possible. A failure or a pair of corresponding
 * review points may require switching Circles. In either case let the new
 * story select the target before considering the old bookmark.
 */
function switchReplay(evidence, current, selection, caseId) {
  const target = evidence.stories.find(story => story.case_id === caseId);
  const point = target.focus;
  const followFocus = current.guide?.event === current.position && Boolean(point);
  if (!target.passed || (followFocus && point.group_key !== current.group.key)) {
    return openReplay(evidence, { story: caseId, section: selection.section });
  }

  const next = openReplay(evidence, {
    story: caseId,
    group: current.group.key,
    circle: selection.circle,
    member: selection.member,
    section: selection.section,
  });
  if (current.group.key === next.group.key && selection.circle === next.stops[0].state.name) {
    next.position = correspondingPosition(
      current.position, current.stops, next.stops, current.guide, next.guide,
    );
  }
  return next;
}

/** An earlier edit can move the focus while leaving a bookmarked index in range. */
function restoreReplay(evidence, choice) {
  if (!choice || choice.source !== evidence.source) return openReplay(evidence);
  const story = evidence.stories.find(item => item.case_id === choice.story);
  if (!story) return openReplay(evidence);
  if (!story.passed) return openReplay(evidence, { story: choice.story });
  const point = story.focus;
  if (point && (point.event !== choice.focusEvent || point.group_key !== choice.focusGroup)) {
    return openReplay(evidence, { story: choice.story });
  }
  return openReplay(evidence, choice);
}

function populate(select, options) {
  select.replaceChildren(...options.map(([value, label]) => new Option(label, value)));
  select.parentElement.hidden = options.length < 2;
}

/**
 * The replay controller owns the only mutable selection. Rebuild navigation
 * only when changing Circle or case. Moving the cursor must preserve open
 * receipts, the member perspective and focus on the initiating button.
 */
function mountViewer(root) {
  const find = id => root.querySelector(`#${id}`);
  const evidence = JSON.parse(find("evidence").content.textContent);
  const { source, stories } = evidence;
  const labels = new Map(stories.map(story => [story.case_id, story.label]));
  const cases = find("variation");
  const circles = find("circle");
  const history = find("history");
  const inspector = find("inspector");
  let view;
  let reader = null;

  populate(cases, Array.from(labels));
  const prefix = "finding/";
  find("source").textContent = source.startsWith(prefix)
    ? `Casebook / ${source.slice(prefix.length)}` : "Casebook";

  function buildNavigation() {
    const { story, group, stops, guide, failure } = view;
    const { name, members } = stops[0].state;
    cases.value = story.case_id;
    populate(circles, story.initial.map(({ state, key }, i) => [
      i, `${story.states[state].name} · ${key}`,
    ]));
    circles.value = String(story.initial.indexOf(group));
    find("title").textContent = evidence.title ?? story.title;
    find("circle-name").textContent = name;
    find("notice").hidden = !failure;
    if (failure) {
      const { phase, number } = failure.location;
      const circle = story.states[failure.after].name;
      find("notice").textContent = `Replay stopped in ${circle} at ${phase} step ${number}. `
        + "See the failed check in the debug toolbox.";
    }

    const years = new Set(stops.slice(1).map(stop => recordedAction(stop.event).at.slice(0, 4)));
    find("history-title").textContent = years.size === 1 ? `${name} · ${[...years][0]}` : name;
    history.replaceChildren(...stops.map((stop, i) =>
      historyRow(stop, i, guide?.event === i, years.size !== 1)
    ));
    const people = Object.entries(members).map(([id, label]) => {
      const item = button("", person(label, id));
      item.dataset.member = id;
      return item;
    });
    const all = button("group-view", "Group");
    all.dataset.member = "";
    find("people").replaceChildren(...people, all);
  }

  function renderMember() {
    const { stops, position, section, id } = view;
    const { state } = stops[position];
    for (const item of find("people").children) {
      item.setAttribute("aria-pressed", String(item.dataset.member === id));
    }
    for (const item of find("sections").children) {
      item.setAttribute("aria-pressed", String(item.dataset.view === section));
    }
    find("identity").replaceChildren(id ? person(state.members[id], id) : "Whole group");
    find("facts").replaceChildren(...accountFacts(state, id));
    const rows = ledgerSections[section](state, id);
    if (!rows.length) rows.push(element("div", "empty", `No ${section} to show at this point.`));
    find("entries").replaceChildren(...rows);
  }

  function showInspector() {
    const { story, stops, position } = view;
    const stop = stops[position];
    const count = stop.checks.length;
    const failed = stop.checks.filter(check => !check.passed).length;
    const status = failed
      ? `${failed} of ${count} failed` : `${count} ${count === 1 ? "check" : "checks"} passed`;
    find("focus-count").textContent = count ? status : "No checks at this event";
    find("focus-count").classList.toggle("reject", failed > 0);
    if (inspector.open) renderChecks(find("checks"), story, stop, position);
    else find("checks").replaceChildren();
  }

  function render() {
    const { stops, position, guide, expanded, disclosed } = view;
    const point = guide?.event === position ? guide : null;
    updateHistory(history, position, disclosed);
    // A supporting chapter can highlight a different participant in this event.
    const origin = reader?.origin;
    const atOrigin = origin && origin.story === view.story.case_id
      && origin.group === view.group.key && origin.position === position;
    renderChange(find, stops[position], point, expanded, labels, atOrigin ? origin.member.id : "");
    renderMember();
    showInspector();
  }

  function bookmark() {
    const { story, group, id, stops, position, section } = view;
    const { state } = stops[position];
    return {
      source, story: story.case_id, group: group.key, circle: state.name, position, section,
      member: id ? { id, name: state.members[id] } : null,
    };
  }

  function save() {
    if (!window.openai?.setWidgetState) return;
    const selection = bookmark();
    const point = view.story.focus;
    const saved = {
      modelContent: { ...selection, event: eventTitle(view.stops[view.position]) },
      privateContent: {
        ...selection, expanded: view.expanded, disclosed: [...view.disclosed],
        focusEvent: point?.event ?? null, focusGroup: point?.group_key ?? null,
      },
    };
    if (reader) reader.save(saved);
    else window.openai.setWidgetState(saved).catch(() => {});
  }

  function openSelection(next) {
    view = next;
    buildNavigation();
    render();
  }

  function changeCase(id, followLink = false) {
    view = followLink ? openReplay(evidence, { story: id }) : switchReplay(evidence, view, bookmark(), id);
    buildNavigation();
    render();
    save();
  }

  cases.addEventListener("change", () => changeCase(cases.value));
  circles.addEventListener("change", () => {
    const group = view.story.initial[circles.selectedIndex];
    view = openReplay(evidence, { story: view.story.case_id, group: group.key, section: view.section });
    buildNavigation();
    render();
    save();
  });
  history.addEventListener("click", event => {
    const target = event.target.closest("button");
    if (!target) return;
    if (target.dataset.receipt) {
      const index = Number(target.dataset.receipt);
      if (view.disclosed.has(index)) view.disclosed.delete(index);
      else view.disclosed.add(index);
      updateHistory(history, view.position, view.disclosed);
    } else {
      view.position = Number(target.dataset.position);
      view.expanded = false;
      render();
    }
    save();
  });
  find("people").addEventListener("click", event => {
    const target = event.target.closest("button[data-member]");
    if (!target) return;
    view.id = target.dataset.member;
    renderMember();
    save();
  });
  find("sections").addEventListener("click", event => {
    const target = event.target.closest("button[data-view]");
    if (!target) return;
    view.section = target.dataset.view;
    renderMember();
    save();
  });
  find("interpret").addEventListener("click", () => {
    if (view.guide?.event !== view.position || !view.guide.interpretation) return;
    view.expanded = !view.expanded;
    renderChange(find, view.stops[view.position], view.guide, view.expanded, labels);
    save();
  });
  find("compare").addEventListener("click", () => {
    const comparison = view.guide?.compare_to;
    if (!view.expanded || !comparison) return;
    changeCase(comparison, true);
    const target = find("interpret").hidden ? cases : find("interpret");
    target.focus({ preventScroll: true });
  });
  inspector.addEventListener("toggle", showInspector);
  if (evidence.narrative) {
    reader = mountChapters(root, evidence, next => {
      inspector.open = false;
      openSelection(next);
      save();
    });
  }

  function restore(saved) {
    const next = reader ? reader.restore(saved) : restoreReplay(evidence, saved?.privateContent);
    if (next) openSelection(next);
  }

  window.addEventListener("openai:set_globals", event => {
    const globals = event.detail?.globals;
    if (globals && "widgetState" in globals) restore(globals.widgetState);
  });
  restore(window.openai?.widgetState);
}
