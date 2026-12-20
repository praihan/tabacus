const root = document.getElementById("tabacus-replay");
const find = selector => root.querySelector(selector);
const all = selector => Array.from(root.querySelectorAll(selector));
const menu = find("#variation");
const replay = find("#replay");
const cases = all("template[data-replay]");
const chapters = all("#chapter-page template").map((template, index) => {
  const { case: id, circle, position, member } = template.dataset;
  const tab = find(`#chapters [data-page="${index}"]`);
  const at = startAt(Number(id), Number(circle));
  return { index, template, tab, at: { ...at, position: Number(position), member } };
});

// The reader keeps its page while the replay explores an independent selection.
let chapter = null;
let selection = null;

// Python chooses the opening Circle and each Circle's focus, failure or ending.
function startAt(index, circle = Number(cases[index].dataset.circle)) {
  const node = cases[index].content.querySelectorAll("template[data-position]")[circle];
  const { position, member, section } = node.dataset;
  return { index, circle, node, position: Number(position), member, section };
}

// Member tokens encode the full ID as text, even for IDs beyond JS integer precision.
function person(at, member = at.member) {
  return at.node.content.querySelector(`.people [data-member="${member}"]`)?.dataset;
}

function compareWith(index) {
  const next = startAt(index);
  const from = selection.node.dataset;
  const to = next.node.dataset;
  if (cases[index].hasAttribute("data-failed") || from.group !== to.group || from.name !== to.name) {
    return next;
  }
  const member = selection.member;
  if (member === "group" || person(next, member)?.name === person(selection).name) {
    next.member = member;
  }
  return next;
}

function turn(page) {
  chapter = page;
  find("#stage").replaceChildren(page.template.content.cloneNode(true));
  for (const { tab, index } of chapters) {
    if (index === page.index) tab.setAttribute("aria-current", "step");
    else tab.removeAttribute("aria-current");
    tab.classList.toggle("past", index < page.index);
  }
  find("#back").disabled = page.index === 0;
  find("#next").textContent = page.template.dataset.next;
}

function inspecting(active) {
  find("#chapter-page").hidden = active;
  find("#inspecting").hidden = !active;
  find(".shell").hidden = !active;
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

function open(at) {
  const story = cases[at.index];
  menu.selectedIndex = at.index;
  find("#title").textContent = story.dataset.title;
  find("#circle-field").replaceWith(story.content.querySelector("#circle-field").cloneNode(true));
  find("#circle").selectedIndex = at.circle;
  replay.replaceChildren(at.node.content.cloneNode(true));
  showSelection(at);
}

// Only the current mode supplies the evidence for a follow-up. During inspection
// the chapter label identifies the return point, even after switching cases.
async function report() {
  if (!window.openai?.setWidgetState) return;
  const at = selection ?? chapter.at;
  const option = menu.options[at.index];
  const circle = at.node.dataset;
  const member = person(at);
  const label = chapter?.tab.dataset.label ?? null;
  const modelContent = {
    source: root.dataset.source, story: option.dataset.story, case: option.textContent,
    caseIndex: at.index, chapter: label, mode: selection ? "Replay" : "Story",
    circle: circle.name, group: circle.group ?? null, event: at.position,
    action: selection ? find('.event[aria-pressed="true"] .action').textContent
      : find("#chapter-event strong").textContent,
    member: member.name ?? "Group", memberId: member.id ?? null,
    section: selection?.section ?? null,
    narration: selection ? null : label,
    subject: selection ? find("#replay .change:not([hidden])").dataset.subject ?? null
      : chapter.template.dataset.subject,
  };
  const message = { modelContent };
  if (new TextEncoder().encode(JSON.stringify(message)).length >= 16 * 1024) return;
  try {
    await window.openai.setWidgetState(message);
  } catch {
    // The host may decline an update. Navigation stays local.
  }
}

if (chapters.length) turn(chapters[0]);
else {
  open(startAt(0));
  find(".shell").hidden = false;
}

menu.addEventListener("change", () => {
  open(startAt(menu.selectedIndex));
  report();
});
root.addEventListener("change", event => {
  if (event.target.id !== "circle") return;
  open(startAt(selection.index, event.target.selectedIndex));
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
    open(chapter.at);
    find("#origin").textContent =
      `From “${chapter.tab.dataset.label}” · ${chapter.template.dataset.subject}’s story`;
    inspecting(true);
    find("#return").focus();
  } else if (button.id === "return") {
    selection = null;
    inspecting(false);
    find("#inspect").focus();
  } else if (data.target != null) {
    open(compareWith(Number(data.target)));
    (find(".change:not([hidden]) #compare") ?? menu).focus({ preventScroll: true });
  } else if (data.position != null) select({ ...selection, position: Number(data.position) });
  else if (data.member != null) select({ ...selection, member: data.member });
  else if (data.view != null) select({ ...selection, section: data.view });
  else return;
  report();
});
