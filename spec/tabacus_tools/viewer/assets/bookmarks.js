// A host can reorder object fields while echoing the same JSON. Walk the small
// bookmark we created, so arbitrary host input cannot dictate the recursion depth.
function sameBookmark(current, saved) {
  if (current === saved) return true;
  if (!current || !saved || typeof current !== "object" || typeof saved !== "object"
    || Array.isArray(current) !== Array.isArray(saved)) return false;
  const keys = Object.keys(current);
  return keys.length === Object.keys(saved).length
    && keys.every(key => Object.hasOwn(saved, key) && sameBookmark(current[key], saved[key]));
}

// A legacy bookmark may use a raw story ID or a qualified [ID, label, occurrence]
// string even for a unique case. Never resolve an ambiguous bare ID by menu order.
function bookmarkedCase({ cases, source }, choice) {
  if (choice?.source !== source) return null;
  const matches = cases.filter(c => c.key === choice.story || c.alias === choice.story);
  if (matches.length === 1) return matches[0];
  const named = matches.filter(c => c.label === choice.label);
  return named.length === 1 ? named[0] : null;
}

function reviewFocus(story) {
  const group = story.circles[story.initial];
  return {
    focusEvent: group.focus, focusGroup: group.focus === null ? null : group.group,
    focusMember: group.focus === null ? null : group.member,
  };
}

function matchesReviewFocus(story, saved) {
  const focus = reviewFocus(story);
  // Older bookmarks recorded the focused event and Circle without the member.
  return (saved.focusEvent ?? null) === focus.focusEvent
    && (saved.focusGroup ?? null) === focus.focusGroup
    && (saved.focusMember === undefined || saved.focusMember === focus.focusMember);
}

// The original viewer saved receipts in opening order. The DOM reports open
// receipts and rows once each, in document order.
function savedIndices(values, first = 0, last = Infinity) {
  if (!Array.isArray(values)) return [];
  const indices = values.filter(i => Number.isInteger(i) && i >= first && i <= last);
  return [...new Set(indices)].sort((a, b) => a - b);
}

// A revision can put a different bill at the same event or row. Legacy
// unversioned bookmarks only tracked receipts and the interpretation.
function savedDisclosures(saved, version, group) {
  const sameRevision = saved.version === version;
  const compatible = sameRevision || saved.version === undefined;
  const hasNote = group.hasInterpretation && group.focus === saved.position;
  return {
    inspector: saved.inspector === true,
    expanded: compatible && hasNote && saved.expanded === true,
    disclosed: compatible ? savedIndices(saved.disclosed, 1, group.end) : [],
    rows: sameRevision ? savedIndices(saved.rows) : [],
  };
}

function resumeReplay(story, saved, version) {
  if (story.failed || !matchesReviewFocus(story, saved)) return null;
  const at = restoreSelection(story, saved);
  if (!at) return null;
  return { at, disclosures: savedDisclosures(saved, version, story.circles[at.circle]) };
}

function resumeBookmark(viewer, state) {
  const { cases, source, version, chapterCount } = viewer;
  if (!chapterCount) {
    // Only an unknown case goes back to the beginning of the menu.
    const story = bookmarkedCase(viewer, state);
    if (!story) return { cursor: { at: startAt(cases[0]) } };
    const cursor = resumeReplay(story, state, version) ?? { at: startAt(story) };
    return { cursor };
  }

  // A guided inspection belongs to this exact chapter and revision.
  if (state?.source !== source || state.version !== version
    || !Number.isInteger(state.index) || state.index < 0 || state.index >= chapterCount) {
    return { page: { index: 0 } };
  }
  const page = { index: state.index, rows: savedIndices(state.rows) };
  const saved = state.replay;
  if (saved?.version !== version) return { page };
  const story = bookmarkedCase(viewer, saved);
  return { page, cursor: story && resumeReplay(story, saved, version) };
}

function replayPoint({ cases, source }, at) {
  return { source, ...destination(cases[at.index], at), section: at.section };
}

// A restored destination and a live view use the same private representation.
function privateState(viewer, { page, cursor }) {
  const { cases, source, version } = viewer;
  let replay = null;
  if (cursor) {
    const { at, disclosures } = cursor;
    const story = cases[at.index];
    const details = disclosures ?? { expanded: false, disclosed: [], inspector: false, rows: [] };
    replay = {
      ...replayPoint(viewer, at), label: story.label, ...reviewFocus(story), version, ...details,
    };
  }
  if (!page) return replay;
  return { source, version, index: page.index, rows: page.rows ?? [], replay };
}

function describeView(viewer, { page, cursor }) {
  const { cases, source } = viewer;
  const replay = cursor ? {
    ...replayPoint(viewer, cursor.at), case: cases[cursor.at.index].label, event: cursor.event,
  } : null;
  if (!page) return replay;
  return {
    source, chapter: page.label, at: destination(cases[page.at.index], page.at),
    replay, case: replay?.case ?? null, circle: replay?.circle ?? null,
    member: cursor?.memberLabel ?? null, event: replay?.event ?? page.event,
    section: replay?.section ?? null,
  };
}

async function saveBookmark(value) {
  if (new TextEncoder().encode(JSON.stringify(value)).length >= 16 * 1024) return;
  try {
    await window.openai.setWidgetState(value);
  } catch {
    // The viewer remains usable when the host declines persistence.
  }
}

// A host can echo a save synchronously. Native toggle events from restoring
// <details> arrive later. Neither should cause another save or disturb focus.
function connectBookmarks(viewer, read, apply) {
  let currentState = null;

  function restore(saved) {
    const state = saved?.privateContent;
    // Recognize our own save before applying any reload rules, including failures.
    if (currentState && sameBookmark(currentState, state)) return;
    const next = resumeBookmark(viewer, state);
    // An older bookmark can resolve to the view already on screen.
    if (currentState && sameBookmark(currentState, privateState(viewer, next))) return;
    apply(next);
    currentState = privateState(viewer, read());
  }

  window.addEventListener("openai:set_globals", event => {
    const globals = event.detail?.globals;
    if (globals && Object.hasOwn(globals, "widgetState")) restore(globals.widgetState);
  });
  restore(window.openai?.widgetState);

  return function save() {
    if (!window.openai?.setWidgetState) return;
    const view = read();
    const state = privateState(viewer, view);
    if (sameBookmark(currentState, state)) return;
    currentState = state;
    saveBookmark({ modelContent: describeView(viewer, view), privateContent: state });
  };
}
