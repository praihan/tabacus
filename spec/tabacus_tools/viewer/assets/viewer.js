const root = document.getElementById("tabacus-replay");
const find = selector => root.querySelector(selector);
const all = selector => Array.from(root.querySelectorAll(selector));
const { version, source } = root.dataset;
const reader = find("#reader");
const chapters = all("#chapter-page template");
const tabs = all("[data-page]");
const menu = find("#variation");
const replay = find("#replay");
const cases = all("template[data-replay]").map(readCase);

// Read the template metadata and available controls once. IDs stay strings.
function readCase(template, index) {
  const option = menu.options[index];
  return {
    index, template, initial: Number(template.dataset.circle),
    failed: template.hasAttribute("data-failed"),
    key: option.dataset.key, alias: option.dataset.alias, label: option.textContent,
    circles: Array.from(template.content.querySelectorAll("template[data-end]"), readCircle),
  };
}

function readCircle(node, circle) {
  const data = node.dataset;
  return {
    node, circle, group: data.group ?? null, name: data.name, end: Number(data.end),
    focus: data.focus == null ? null : Number(data.focus),
    hasInterpretation: Boolean(node.content.querySelector(".interpret")),
    position: Number(data.position), member: data.member, section: data.section,
    sections: Array.from(node.content.querySelectorAll("[data-view]"), b => b.dataset.view),
    people: Array.from(node.content.querySelectorAll(".people [data-id]"), button => ({
      token: button.dataset.member, id: button.dataset.id, name: button.dataset.name,
    })),
  };
}

function visibleRows(container) {
  return Array.from(container.querySelectorAll(".entries:not([hidden]) > details:not([hidden])"));
}

function openRows(container) {
  return visibleRows(container).flatMap((row, i) => row.open ? [i] : []);
}

function restoreRows(container, rows) {
  if (!rows.length) return;
  const open = new Set(rows);
  visibleRows(container).forEach((row, i) => { if (open.has(i)) row.open = true; });
}

function setReceipt(button, open) {
  button.nextElementSibling.hidden = !open;
  button.setAttribute("aria-expanded", String(open));
}

function readDisclosures() {
  const receipts = replay.querySelectorAll('[data-receipt][aria-expanded="true"]');
  return {
    expanded: Boolean(replay.querySelector(".change:not([hidden]) details[open]")),
    disclosed: Array.from(receipts, b => Number(b.dataset.receipt)),
    inspector: replay.querySelector("#inspector").open, rows: openRows(replay),
  };
}

function restoreDisclosures({ expanded, disclosed, inspector, rows }) {
  const open = new Set(disclosed);
  for (const button of replay.querySelectorAll("[data-receipt]")) {
    setReceipt(button, open.has(Number(button.dataset.receipt)));
  }
  const note = replay.querySelector(".change:not([hidden]) details");
  if (note) note.open = expanded;
  replay.querySelector("#inspector").open = inspector;
  restoreRows(replay, rows);
}

// Inspect keeps the originating chapter even when the replay moves elsewhere.
let chapter = null;
let selection = null;

function origin(index) {
  return chapterSelection(cases, chapters[index]?.dataset, tabs[index]?.dataset.anchor);
}

function brokenChapter() {
  chapter = null;
  find("#chapter-error").hidden = false;
  open(startAt(cases[0]));
}

function turn(index, rows = []) {
  if (!origin(index)) return brokenChapter();
  chapter = index;
  selection = null;
  const page = chapters[index];
  find("#stage").replaceChildren(page.content.cloneNode(true));
  restoreRows(find("#stage"), rows);
  tabs.forEach((tab, i) => {
    if (i === index) tab.setAttribute("aria-current", "step");
    else tab.removeAttribute("aria-current");
    tab.classList.toggle("past", i < index);
  });
  find("#back").disabled = index === 0;
  find("#next").textContent = page.dataset.next;
  find("#chapter-error").hidden = true;
  find("#chapter-page").hidden = false;
  find("#inspecting").hidden = true;
  find(".shell").hidden = true;
}

function isVisible(data, { position, member, section }) {
  return (data.at == null || Number(data.at) === position)
    && (data.from == null || position >= Number(data.from))
    && (data.until == null || position < Number(data.until))
    && (data.for == null || data.for === member)
    && (data.section == null || data.section === section)
    && (data.members == null || member === "group" || data.members.split(" ").includes(member));
}

// Within a mounted Circle, ledger details belong to the view and notes to the event.
function select(next) {
  if (selection.position === next.position && selection.member === next.member
    && selection.section === next.section) return;
  for (const row of replay.querySelectorAll(".entries details[open]")) row.open = false;
  if (selection.position !== next.position) {
    for (const note of replay.querySelectorAll(".change details[open]")) note.open = false;
  }
  showSelection(next);
}

function showSelection(next) {
  selection = next;
  const { position, member, section } = selection;
  for (const button of replay.querySelectorAll("[data-position]")) {
    const n = Number(button.dataset.position);
    button.setAttribute("aria-pressed", String(n === position));
    button.classList.toggle("future", n > position);
    const later = button.querySelector(".later");
    if (later) later.hidden = n <= position;
  }
  for (const button of replay.querySelectorAll("[data-member]")) {
    button.setAttribute("aria-pressed", String(button.dataset.member === member));
  }
  for (const button of replay.querySelectorAll("[data-view]")) {
    button.setAttribute("aria-pressed", String(button.dataset.view === section));
  }
  const filters = "[data-at], [data-from], [data-until], [data-for], [data-section], [data-members]";
  for (const panel of replay.querySelectorAll(filters)) {
    panel.hidden = !isVisible(panel.dataset, selection);
  }
  // Python puts the default first and marks any chapter-specific explanations.
  const explanations = all("#replay .change:not([hidden])");
  const active = explanations.find(panel =>
    panel.dataset.origins?.split(" ").includes(String(chapter))
  ) ?? explanations[0];
  for (const panel of explanations) panel.hidden = panel !== active;
  const entries = replay.querySelector(".entries:not([hidden])");
  const empty = entries.querySelector(".empty");
  if (empty) empty.hidden = !!entries.querySelector("details:not([hidden])");
}

function open(at, disclosures) {
  const { index, circle } = at;
  const story = cases[index];
  const body = story.template.content;
  menu.selectedIndex = index;
  find("#title").textContent = story.template.dataset.title;
  find("#circle-field").replaceWith(body.querySelector("#circle-field").cloneNode(true));
  find("#circle").selectedIndex = circle;
  replay.replaceChildren(story.circles[circle].node.content.cloneNode(true));
  if (story.failed) replay.prepend(body.querySelector("#notice").cloneNode(true));
  if (reader) {
    find("#chapter-page").hidden = true;
    find("#inspecting").hidden = chapter === null;
    if (chapter !== null) find("#origin").textContent = chapters[chapter].dataset.origin;
  }
  find(".shell").hidden = false;
  showSelection(at);
  if (disclosures) restoreDisclosures(disclosures);
}

function readView() {
  const page = chapter === null ? null : {
    index: chapter, label: tabs[chapter].dataset.label, at: origin(chapter),
    event: find("#chapter-event strong").textContent, rows: openRows(find("#stage")),
  };
  const cursor = selection && {
    at: selection, event: replay.querySelector('.event[aria-pressed="true"] .action').textContent,
    memberLabel: replay.querySelector(".app-user:not([hidden])").textContent,
    disclosures: readDisclosures(),
  };
  return { page, cursor };
}

function restoreView({ page, cursor }) {
  if (page) {
    turn(page.index, page.rows);
    if (chapter === null) return; // The chapter link was broken.
  }
  if (cursor) open(cursor.at, cursor.disclosures);
}

const save = connectBookmarks(
  { cases, source, version, chapterCount: chapters.length }, readView, restoreView,
);

menu.addEventListener("change", () => {
  open(switchCase(cases, selection, menu.selectedIndex));
  save();
});
root.addEventListener("change", event => {
  if (event.target.id !== "circle") return;
  const story = cases[selection.index];
  open(startAt(story, story.circles[event.target.selectedIndex], selection.section));
  find("#circle").focus({ preventScroll: true });
  save();
});
root.addEventListener("toggle", event => {
  if (event.target.matches("details")) save();
}, true);
root.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  const data = button.dataset;
  if (data.receipt != null) {
    setReceipt(button, button.getAttribute("aria-expanded") !== "true");
  } else if (data.page != null) turn(Number(data.page));
  else if (button.id === "back") turn(chapter - 1);
  else if (button.id === "next") turn((chapter + 1) % chapters.length);
  else if (button.id === "inspect") {
    const at = origin(chapter);
    if (!at) brokenChapter();
    else {
      open(at);
      find("#return").focus();
    }
  } else if (button.id === "return") {
    turn(chapter, openRows(find("#stage")));
    find("#inspect").focus();
  } else if (data.target != null) {
    open(startAt(cases[Number(data.target)]));
    (find(".change:not([hidden]) .interpret") ?? menu).focus({ preventScroll: true });
  } else if (data.position != null) select({ ...selection, position: Number(data.position) });
  else if (data.member != null) select({ ...selection, member: data.member });
  else if (data.view != null) select({ ...selection, section: data.view });
  else return;
  save();
});
