const root = document.getElementById("tabacus-replay");
const find = selector => root.querySelector(selector);
const all = selector => Array.from(root.querySelectorAll(selector));
const reader = find("#reader");
const menu = find("#variation");
const replay = find("#replay");
const cases = all("template[data-replay]").map(readCase);
const chapters = all("#chapter-page template").map((template, index) => {
  const tab = find(`#chapters [data-page="${index}"]`);
  const anchor = template.dataset.anchor;
  return { index, template, tab, anchor, at: chapterSelection(cases, anchor) };
});

// Read the template metadata and available controls once. IDs stay strings.
function readCase(template, index) {
  const option = menu.options[index];
  return {
    index, template, initial: Number(template.dataset.circle),
    failed: template.hasAttribute("data-failed"),
    id: option.dataset.story, label: option.textContent,
    circles: Array.from(template.content.querySelectorAll("template[data-end]"), readCircle),
  };
}

function readCircle(node, circle) {
  const data = node.dataset;
  return {
    node, circle, group: data.group ?? null, name: data.name, end: Number(data.end),
    focus: data.focus == null ? null : Number(data.focus),
    position: Number(data.position), member: data.member, section: data.section,
    people: Array.from(node.content.querySelectorAll(".people [data-id]"), button => ({
      token: button.dataset.member, id: button.dataset.id, name: button.dataset.name,
    })),
  };
}

// Inspect keeps the originating chapter even when the replay moves elsewhere.
let chapter = null;
let selection = null;

function origin(page) {
  return page && page.anchor === page.template.dataset.anchor ? page.at : null;
}

function brokenChapter() {
  chapter = null;
  find("#chapter-error").hidden = false;
  open(startAt(cases[0]));
}

function turn(page) {
  if (!origin(page)) return brokenChapter();
  // Returning from Inspect reveals the same chapter, including open rows.
  if (chapter !== page) {
    find("#stage").replaceChildren(page.template.content.cloneNode(true));
    find("#stage .chapter-caption")?.setAttribute("open", "");
  }
  chapter = page;
  selection = null;
  for (const { tab, index } of chapters) {
    if (index === page.index) tab.setAttribute("aria-current", "step");
    else tab.removeAttribute("aria-current");
    tab.classList.toggle("past", index < page.index);
  }
  find("#back").disabled = page.index === 0;
  find("#next").textContent = page.template.dataset.next;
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
  showSelection(next, selection.position !== next.position || selection.member !== next.member);
}

function showSelection(next, updateEvidence = true) {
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
  if (updateEvidence) showEvidence(selection);
  const entries = replay.querySelector(".entries:not([hidden])");
  const empty = entries.querySelector(".empty");
  if (empty) empty.hidden = !!entries.querySelector("details:not([hidden])");
}

// The inspection origin wins when several chapters share a destination.
// A chapter's subject belongs to its copy, independent of the member being viewed.
function bindStory(at) {
  for (const page of [chapter, ...chapters]) {
    const to = origin(page);
    if (!to || to.index !== at.index || to.circle !== at.circle) continue;
    const panel = replay.querySelector(`.change[data-at="${to.position}"]`);
    if (panel.dataset.narration) continue;

    const { content, dataset } = page.template;
    panel.dataset.narration = page.tab.dataset.label;
    panel.dataset.subject = dataset.subject;
    const recorded = panel.querySelector(".recorded");
    panel.querySelector(".event-reference").append(" · ", recorded.querySelector("h2").textContent);
    recorded.replaceWith(content.querySelector(".chapter-copy").cloneNode(true));
    panel.querySelector(".direct-note")?.remove();
    const caption = content.querySelector(".chapter-caption");
    if (caption) panel.querySelector(".story-links").prepend(caption.cloneNode(true));
  }
}

function open(at) {
  const { index, circle } = at;
  const story = cases[index];
  const body = story.template.content;
  menu.selectedIndex = index;
  find("#title").textContent = story.template.dataset.title;
  find("#circle-field").replaceWith(body.querySelector("#circle-field").cloneNode(true));
  find("#circle").selectedIndex = circle;
  replay.replaceChildren(story.circles[circle].node.content.cloneNode(true));
  if (reader) {
    find("#chapter-page").hidden = true;
    find("#inspecting").hidden = chapter === null;
    if (chapter !== null) {
      find("#origin").textContent =
        `From “${chapter.tab.dataset.label}” · ${chapter.template.dataset.subject}’s story`;
      bindStory(at);
    }
  }
  find(".shell").hidden = false;
  showSelection(at);
}

// Report only the current selection for follow-ups. Opening a walkthrough
// always uses its intended starting point, even if the host has old state.
async function report() {
  if (!window.openai?.setWidgetState) return;
  const at = selection ?? origin(chapter);
  const story = cases[at.index];
  const circle = story.circles[at.circle];
  const person = circle.people.find(p => p.token === at.member);
  const panel = selection && find("#replay .change:not([hidden])");
  const label = chapter?.tab.dataset.label ?? null;
  const modelContent = {
    source: root.dataset.source, story: story.id, case: story.label, caseIndex: at.index,
    chapter: label, mode: selection ? "Replay" : "Story",
    circle: circle.name, group: circle.group, event: at.position,
    action: selection ? find('.event[aria-pressed="true"] .action').textContent
      : find("#chapter-event strong").textContent,
    member: person?.name ?? "Group", memberId: person?.id ?? null,
    section: selection?.section ?? null,
    narration: panel ? panel.dataset.narration ?? null : label,
    subject: panel ? panel.dataset.subject ?? null : chapter.template.dataset.subject,
  };
  const message = { modelContent };
  if (new TextEncoder().encode(JSON.stringify(message)).length >= 16 * 1024) return;
  try {
    await window.openai.setWidgetState(message);
  } catch {
    // The host may decline an update. Navigation stays local.
  }
}

if (reader) turn(chapters[0]);
else open(startAt(cases[0]));

menu.addEventListener("change", () => {
  open(switchCase(cases, selection, menu.selectedIndex));
  report();
});
root.addEventListener("change", event => {
  if (event.target.id !== "circle") return;
  const story = cases[selection.index];
  open(startAt(story, story.circles[event.target.selectedIndex], selection.section));
  find("#circle").focus({ preventScroll: true });
  report();
});
root.addEventListener("click", event => {
  const button = event.target.closest("button");
  if (!button) return;
  const data = button.dataset;
  if (data.receipt != null) {
    const expanded = button.getAttribute("aria-expanded") === "true";
    button.nextElementSibling.hidden = expanded;
    button.setAttribute("aria-expanded", String(!expanded));
    return;
  } else if (data.page != null) turn(chapters[Number(data.page)]);
  else if (button.id === "back") turn(chapters[chapter.index - 1]);
  else if (button.id === "next") turn(chapters[(chapter.index + 1) % chapters.length]);
  else if (button.id === "inspect") {
    const at = origin(chapter);
    if (!at) brokenChapter();
    else {
      open(at);
      find("#return").focus();
    }
  } else if (button.id === "return") {
    turn(chapter);
    find("#inspect").focus();
  } else if (data.target != null) {
    open(switchCase(cases, selection, Number(data.target), true));
    (find(".change:not([hidden]) #compare") ?? menu).focus({ preventScroll: true });
  } else if (data.position != null) select({ ...selection, position: Number(data.position) });
  else if (data.member != null) select({ ...selection, member: data.member });
  else if (data.view != null) select({ ...selection, section: data.view });
  else return;
  report();
});
