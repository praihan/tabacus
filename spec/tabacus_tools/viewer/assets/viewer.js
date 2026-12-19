const root = document.getElementById("tabacus-replay");
const find = selector => root.querySelector(selector);
const all = selector => Array.from(root.querySelectorAll(selector));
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

function origin(index) {
  return chapterSelection(cases, chapters[index]?.dataset, tabs[index]?.dataset.anchor);
}

function brokenChapter() {
  chapter = null;
  find("#chapter-error").hidden = false;
  open(startAt(cases[0]));
}

function turn(index) {
  if (!origin(index)) return brokenChapter();
  const page = chapters[index];
  // Returning from Inspect reveals the same chapter, including open rows.
  if (chapter !== index) find("#stage").replaceChildren(page.content.cloneNode(true));
  chapter = index;
  selection = null;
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
  showEvidence(selection);
  const entries = replay.querySelector(".entries:not([hidden])");
  const empty = entries.querySelector(".empty");
  if (empty) empty.hidden = !!entries.querySelector("details:not([hidden])");
}

// The inspection origin wins when several chapters share a destination.
// A chapter's subject belongs to its copy, independent of the member being viewed.
function bindStory(at) {
  const order = [chapter, ...chapters.keys()];
  for (const i of order) {
    const to = origin(i);
    if (!to || to.index !== at.index || to.circle !== at.circle) continue;
    const panel = replay.querySelector(`.change[data-at="${to.position}"]`);
    if (panel.dataset.narration) continue;

    const { content, dataset } = chapters[i];
    panel.dataset.narration = tabs[i].dataset.label;
    panel.dataset.subject = dataset.subject;
    const copy = panel.querySelector(".authored");
    const heading = copy.querySelector(".story-heading");
    // Keep the recorded action visible next to the evidence when replacing its headline.
    panel.querySelector(".event-reference").append(" · ", heading.textContent);
    heading.textContent = content.querySelector("#chapter-title").textContent;
    copy.querySelector(".byline").textContent = dataset.subject + "’s story";
    copy.querySelector(".credit").textContent =
      dataset.kind === "assessment" ? "AI assessment" : "AI narration";
    const reason = copy.querySelector(".reason");
    reason.textContent = content.querySelector("#narration").textContent;
    reason.hidden = false;
    copy.querySelector(".direct-note")?.remove();
    const caption = content.querySelector("#chapter-caption");
    if (caption) {
      const details = document.createElement("details");
      details.className = "chapter-caption";
      const summary = document.createElement("summary");
      summary.textContent = dataset.captionLabel || "Story note";
      const text = document.createElement("p");
      text.textContent = caption.textContent;
      details.append(summary, text);
      copy.querySelector(".story-links").prepend(details);
    }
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
  if (story.failed) replay.prepend(body.querySelector("#notice").cloneNode(true));
  if (reader) {
    find("#chapter-page").hidden = true;
    find("#inspecting").hidden = chapter === null;
    if (chapter !== null) {
      find("#origin").textContent = chapters[chapter].dataset.origin;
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
  const page = chapters[chapter];
  const panel = selection && find("#replay .change:not([hidden])");
  const label = tabs[chapter]?.dataset.label ?? null;
  const modelContent = {
    source: root.dataset.source, story: story.id, case: story.label, caseIndex: at.index,
    chapter: label, mode: selection ? "Replay" : "Story",
    circle: circle.name, group: circle.group, event: at.position,
    action: selection ? find('.event[aria-pressed="true"] .action').textContent
      : find("#chapter-event strong").textContent,
    member: person?.name ?? "Group", memberId: person?.id ?? null,
    section: selection?.section ?? null,
    narration: panel ? panel.dataset.narration ?? null : label,
    subject: panel ? panel.dataset.subject ?? null : page.dataset.subject,
  };
  const message = { modelContent };
  if (new TextEncoder().encode(JSON.stringify(message)).length >= 16 * 1024) return;
  try {
    await window.openai.setWidgetState(message);
  } catch {
    // The host may decline an update. Navigation stays local.
  }
}

if (reader) turn(0);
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
