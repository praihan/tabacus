// Load the same scripts, in the same order, as the Python renderer.
// Node's VM keeps viewer functions isolated from the test runner.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

const model = {};
const scripts = require("../assets/scripts.json");
for (const script of [...scripts, "chapters.js"]) {
  const source = join(__dirname, "../assets", script);
  runInNewContext(readFileSync(source, "utf8"), model, { filename: source });
}

test("checks stay on their local snapshot, including before the first edit", () => {
  const initial = { key: "home", state: 0 };
  const setup = {
    location: { group_key: "home", phase: "fixture" },
    step: { kind: "RecordedAction" },
    observation: { kind: "Accepted" },
    passed: true,
    before: 0,
    after: 1,
  };
  const check = { ...setup, observation: { kind: "Comparison" }, after: 0 };
  const other = { ...setup, location: { group_key: "studio" }, after: 2 };
  const failure = { ...check, before: 1, after: 1, passed: false };
  const story = {
    states: ["empty", "charged", "studio"],
    steps: [check, setup, other, failure],
    final: [{ key: "home", state: 1 }],
  };
  const stops = model.timeline(story, initial);

  assert.equal(stops.length, 2);
  assert.equal(stops[0].checks[0], check);
  assert.equal(stops[1].state, "charged");
  assert.equal(stops[1].event, setup);
  assert.equal(stops[1].checks[0], failure);
});

test("attempts remain visible even if the ledger does not advance", () => {
  const rejection = {
    location: { group_key: null },
    step: { kind: "Rejects" },
    observation: { kind: "Rejected" },
    passed: true,
    before: 0,
    after: 0,
  };
  const unexpected = { ...rejection, observation: { kind: "Accepted" }, passed: false };
  const story = {
    states: ["unchanged"],
    steps: [rejection, unexpected],
    final: [{ key: null, state: 0 }],
  };
  const stops = model.timeline(story, { key: null, state: 0 });

  assert.equal(stops.length, 3);
  assert.equal(stops[1].checks[0], rejection);
  assert.equal(stops[2].checks[0], unexpected);
  assert.equal(stops[2].state, "unchanged");
});

test("variation changes preserve an intermediate event or follow the ending", () => {
  const short = [0, 1, 2];
  const long = [0, 1, 2, 3, 4];
  assert.equal(model.correspondingPosition(1, short, long), 1);
  assert.equal(model.correspondingPosition(2, short, long), 4);
  assert.equal(model.correspondingPosition(3, long, short), 2);
});

test("the focus follows the same question when the next case adds setup or a continuation", () => {
  const oldStops = [0, 1, 2];
  const newStops = [0, 1, 2, 3, 4];
  const move = n => model.correspondingPosition(n, oldStops, newStops, { event: 2 }, { event: 3 });
  assert.equal(move(0), 0);
  assert.equal(move(1), 1);
  assert.equal(move(2), 3);
});

const ana = { id: 1, name: "Ana" };
const bo = { id: 2, name: "Bo" };
const cy = { id: 3, name: "Cy" };
const dev = { id: 4, name: "Dev" };
const members = { 1: "Ana", 2: "Bo", 3: "Cy", 4: "Dev" };
const transfer = (sender, recipient, amount) => ({ sender, recipient, amount });

test("retaining or reordering a multi-recipient plan is different from replacing a recipient", () => {
  const one = transfer(ana, bo, 500);
  const two = transfer(ana, cy, 501);
  const before = { suggestions: [one, two] };
  const after = { suggestions: [two] };
  const instructions = Array.from(model.memberPlan(before, "1"), t => t.instruction);
  assert.deepEqual(instructions, ["Pay Bo $5", "Pay Cy $5.01"]);
  assert.equal(model.partnersChanged(before, after, "1"), true);
  assert.equal(model.partnersChanged(before, { suggestions: [two, one] }, "1"), false);
  assert.equal(model.partnersChanged(before, { suggestions: [{ ...one, amount: 200 }, two] }, "1"), false);
  assert.equal(model.memberPlan(before, "3")[0].instruction, "Collect $5.01 from Ana");
});

test("an unchanged debt can hide a new recipient, even for a bystander", () => {
  const before = {
    members, expenses: {}, balances: { 1: -1000, 2: -2000, 3: 2000, 4: 1000 },
    suggestions: [transfer(ana, dev, 1000), transfer(bo, cy, 2000)],
  };
  const state = {
    members, expenses: {}, balances: { 1: -1000, 2: -1000, 3: 1000, 4: 1000 },
    suggestions: [transfer(ana, cy, 1000), transfer(bo, dev, 1000)],
  };
  const edit = { recorder: bo, action: { kind: "Pay", ...transfer(bo, cy, 1000) } };
  const event = { before: 0, after: 1, passed: true, observation: { kind: "Accepted", edit } };
  const stop = { before, state, event };
  assert.equal(model.affectedMember(stop), "1");
  assert.match(model.describeChange(stop, "1")[0], /Ana.*recipient changed/);
  assert.equal(model.affectedMember(stop, "2"), "2");
});

test("a chapter aligns suggestions by sender across a recipient swap", () => {
  const before = { suggestions: [transfer(ana, dev, 10000), transfer(bo, cy, 20000)] };
  const state = { suggestions: [transfer(bo, dev, 10000), transfer(ana, cy, 10000)] };
  const [first, second] = model.suggestionsBySender({ before, state });
  assert.equal(first.sender, ana);
  assert.equal(first.before[0], before.suggestions[0]);
  assert.equal(first.now[0], state.suggestions[1]);
  assert.equal(second.sender, bo);
  assert.equal(second.before[0], before.suggestions[1]);
  assert.equal(second.now[0], state.suggestions[0]);
});

test("plan changes preserve split payments, new and former senders, and empty plans", () => {
  const other = { id: 5, name: ana.name };
  const before = { suggestions: [transfer(ana, dev, 1001), transfer(ana, cy, 999)] };
  const state = { suggestions: [transfer(other, dev, 1001)] };
  const rows = model.suggestionsBySender({ before, state });
  assert.equal(rows.length, 2);
  assert.deepEqual(Array.from(rows[0].before), before.suggestions);
  assert.equal(rows[0].now.length, 0);
  assert.equal(rows[1].before.length, 0);
  assert.deepEqual(Array.from(rows[1].now), state.suggestions);
  const empty = { suggestions: [] };
  assert.equal(model.suggestionsBySender({ before: empty, state: empty }).length, 0);
});

test("a correction names the changed share and leaves the other agreement alone", () => {
  const october = { shares: { 1: 25000, 2: 75000 } };
  const snapshot = amount => ({
    members,
    expenses: { "september-rent": { shares: { 2: amount } }, "october-rent": october },
  });
  const stop = { before: snapshot(40000), state: snapshot(50000) };
  assert.deepEqual(Array.from(model.shareChanges(stop, "2")), [
    "Bo’s share of September rent went from $400 to $500",
  ]);
});

test("a failed rejection check is a trial, never an applied payment", () => {
  const attempt = { recorder: ana, action: { kind: "Pay", ...transfer(ana, bo, 1200) } };
  const event = {
    location: { group_key: null }, step: { kind: "Rejects", attempt, because: "test" },
    observation: { kind: "Accepted", edit: attempt }, passed: false, before: 0, after: 0,
  };
  const stop = { event, state: { members } };
  assert.match(model.eventTitle(stop), /tried to record/);
  assert.match(model.describeChange(stop, "1")[0], /Trial only/);
  assert.match(model.checkText(event, members)[1], /No edit was committed/);
  const initial = { key: null, state: 0 };
  const story = { states: [{}, {}], final: [initial], steps: [{ ...event, after: 1 }] };
  assert.throws(() => model.timeline(story, initial), /cannot commit/);
  story.steps = [{ ...event, before: 1 }];
  assert.throws(() => model.timeline(story, initial), /does not follow/);
  story.steps = [];
  story.final = [{ key: null, state: 1 }];
  assert.throws(() => model.timeline(story, initial), /final ledger/);
});

test("failed assertions distinguish absences, zeroes, signed amounts and payment recorders", () => {
  const check = {
    step: { kind: "BalanceEquals", member: ana },
    passed: false, observation: { kind: "Comparison", expected: -900, actual: -1000 },
  };
  const lines = model.checkText(check, members);
  assert.match(lines[0], /Expected.*Ana.*Owes \$9/);
  assert.match(lines[1], /Observed.*Ana.*Owes \$10/);
  const describe = (kind, value) => model.comparisonText({ kind, payment: { id: "bill" } }, value, members);
  assert.match(describe("PaymentAmount", 0), /\$0/);
  assert.match(describe("PaymentAmount", { kind: "Missing", subject: "bill" }), /No record/);
  assert.match(describe("PaymentRecorder", ana), /Ana/);
  const recording = { kind: "Recording", member: bo, at: "2026-10-01T17:00:00+00:00" };
  assert.match(describe("PaymentRecording", recording), /Bo.*Oct 1, 2026.*17:00 UTC/);
});

test("payment counts and gross totals label the same filters on both sides of a check", () => {
  const filters = { sender: ana, recipient: bo, after: { id: "first-half" } };
  const count = { kind: "PaymentCountEquals", ...filters };
  assert.equal(model.comparisonText(count, 0, members), "Payment count from Ana to Bo after “first-half” · 0");
  assert.equal(model.comparisonText({ kind: "PaymentCountEquals" }, 3, members), "Payment count · 3");
  const total = { kind: "PaymentTotalEquals", ...filters };
  const lines = model.checkText({
    step: total, passed: false, observation: { kind: "Comparison", expected: 12000, actual: 6101 },
  }, members);
  assert.equal(lines[0], "Expected · Gross payment total from Ana to Bo after “first-half” · $120");
  assert.equal(lines[1], "Observed · Gross payment total from Ana to Bo after “first-half” · $61.01");
  assert.equal(model.comparisonText(total, { kind: "Missing", subject: "first-half" }, members),
    "No record for first-half");
});

test("restoring an incompatible bookmark cannot leak a perspective across Circles", () => {
  const home = { key: "home", state: 0 };
  const work = { key: "work", state: 1 };
  const initial = [home, work];
  const empty = { expenses: {}, suggestions: [], balances: { 1: 0, 2: 0 } };
  const states = [
    { ...empty, name: "Home", members: { 1: "Ana", 2: "Bo" } },
    { ...empty, name: "Work", members: { 1: "Cy", 2: "Dev" } },
  ];
  const story = { case_id: "two", states, initial, final: initial, passed: true, steps: [] };
  const evidence = { stories: [story] };
  const choice = {
    story: "two", group: "work", circle: "Work", member: { id: "2", name: "Bo" },
    section: "__proto__", position: 7, disclosed: [0, 1, -1, 7], expanded: true,
  };
  const restored = model.openReplay(evidence, choice);
  assert.equal(restored.id, "1");
  assert.equal(restored.position, 0);
  assert.equal(restored.section, "expenses");
  assert.equal(restored.disclosed.size, 0);
  assert.equal(restored.expanded, false);
  const valid = { ...choice, member: { id: "2", name: "Dev" }, section: "members" };
  assert.equal(model.openReplay(evidence, valid).id, "2");
  assert.equal(model.openReplay(evidence, { ...valid, member: null }).id, "");
});

test("a moved focus wins over an older in-range bookmark", () => {
  const initial = [{ key: null, state: 0 }];
  const attempt = {
    location: { group_key: null }, step: { kind: "Rejects" },
    observation: { kind: "Rejected" }, before: 0, after: 0, passed: true,
  };
  const story = {
    case_id: "replay", initial, final: initial, steps: [attempt, attempt], passed: true,
    focus: { group_key: null, event: 2, member_id: 3 },
    states: [{ name: "Home", members }],
  };
  const evidence = { source: "item", stories: [story] };
  const saved = { source: "item", story: "replay", position: 1, focusEvent: 1, focusGroup: null };
  assert.equal(model.restoreReplay(evidence, saved).position, 2);
  assert.equal(model.restoreReplay(evidence, { ...saved, focusEvent: 2 }).position, 1);
});

test("changing case can move the review focus or failure to a different Circle", () => {
  const initial = [{ key: "a", state: 0 }, { key: "b", state: 1 }];
  const empty = { members, expenses: {}, suggestions: [], balances: { 1: 0, 2: 0, 3: 0, 4: 0 } };
  const states = [{ ...empty, name: "Shared" }, { ...empty, name: "Shared" }];
  const attempt = {
    location: { group_key: "b" }, step: { kind: "Rejects" },
    observation: { kind: "Rejected" }, before: 1, after: 1, passed: true,
  };
  const original = { states, initial, final: initial, passed: true, steps: [] };
  const alternative = {
    ...original, case_id: "two", steps: [attempt],
    focus: { group_key: "b", event: 1, member_id: 2 },
  };
  const failure = { ...original, case_id: "failed", passed: false, steps: [{ ...attempt, passed: false }] };
  const evidence = { stories: [alternative, failure] };
  const current = { group: initial[0], guide: { event: 1 }, position: 1 };
  const selection = { circle: "Shared", member: { id: "1", name: "Ana" }, section: "payments" };
  const guided = model.switchReplay(evidence, current, selection, "two");
  assert.equal(guided.group.key, "b");
  assert.equal(guided.id, "2");
  assert.equal(guided.position, 1);
  assert.equal(guided.section, "payments");
  const failed = model.switchReplay(evidence, current, selection, "failed");
  assert.equal(failed.group.key, "b");
  assert.equal(failed.failure, failure.steps.at(-1));
  assert.equal(failed.stops[failed.position].checks[0].passed, false);
});

test("comparison navigation stays visible with a missing or collapsed interpretation", () => {
  const controls = {
    compare: {}, interpret: { setAttribute() {} }, "focus-note": {}, reading: { replaceChildren() {} },
  };
  const labels = new Map([["other", "Control"]]);
  const show = focus => model.renderFocus(id => controls[id], focus, null, null, false, labels);

  for (const interpretation of [null, { question: "Why did the balance change?" }]) {
    show({ compare_to: "other", interpretation });
    assert.equal(controls.compare.hidden, false);
    assert.equal(controls.compare.textContent, "Compare with “Control” →");
    assert.equal(controls.interpret.hidden, !interpretation);
    assert.equal(controls["focus-note"].hidden, true);
  }

  show(null);
  assert.equal(controls.compare.hidden, true);
  assert.equal(controls.interpret.hidden, true);
});

test("comparison links and bookmarks distinguish cases with the same local story ID", () => {
  const initial = [{ key: null, state: 0 }];
  const attempt = {
    location: { group_key: null }, step: { kind: "Rejects" },
    observation: { kind: "Rejected" }, before: 0, after: 0, passed: true,
  };
  const shared = {
    story_id: "rent", initial, final: initial, steps: [attempt], passed: true,
    states: [{ name: "Home", members }],
  };
  const first = {
    ...shared, case_id: "left", label: "Today",
    focus: { group_key: null, event: 1, member_id: 1, compare_to: "right" },
  };
  const second = {
    ...shared, case_id: "right", label: "Tomorrow",
    focus: { group_key: null, event: 1, member_id: 2, compare_to: "left" },
  };
  const evidence = { source: "comparison", stories: [first, second] };
  const left = model.openReplay(evidence);
  const right = model.openReplay(evidence, { story: left.guide.compare_to });
  assert.equal(right.story.label, "Tomorrow");
  assert.equal(right.id, "2");
  assert.equal(model.openReplay(evidence, { story: right.guide.compare_to }).story, first);
  const saved = { source: "comparison", story: "right", focusEvent: 1, focusGroup: null };
  assert.equal(model.restoreReplay(evidence, saved).story, second);
  assert.equal(model.switchReplay(evidence, left, {}, "right").story, second);
});

test("a supporting chapter opens the exact attempt without moving the review focus", () => {
  const group = { key: "home", state: 0 };
  const attempt = {
    location: { group_key: group.key }, step: { kind: "Rejects" },
    observation: { kind: "Rejected" }, before: 0, after: 0, passed: true,
  };
  const story = {
    story_id: "local", case_id: "first", initial: [group], final: [group], passed: true,
    states: [{ name: "Home", members }], steps: [attempt, attempt],
    focus: { group_key: group.key, event: 1, member_id: 1 },
  };
  const other = { ...story, case_id: "second" };
  const evidence = { stories: [story, other] };
  const at = { story: "second", group: "home", circle: "Home", position: 2, member: { id: "3", name: "Cy" } };
  const view = model.chapterView(evidence, at);
  assert.equal(view.story, other);
  assert.equal(view.position, 2);
  assert.equal(view.id, "3");
  assert.equal(view.guide.event, 1);
  assert.equal(model.openReplay(evidence, { story: "second" }).position, 1);

  // Even if openReplay could find a plausible default, the chapter must fail closed.
  for (const change of [
    { story: "local" }, { group: "work" }, { position: 0 }, { position: 3 },
    { circle: "Other" }, { member: { id: "1", name: "Cy" } }, { member: null },
  ]) {
    assert.equal(model.chapterView(evidence, { ...at, ...change }), null);
  }
});

test("a receipt follows the exact reference and reads the chapter's prior and current bill", () => {
  const state = (id, charge) => ({
    name: "Home", members, expenses: { dinner: { charge, paid_by: { [id]: charge } } },
  });
  const initial = { key: null, state: 0 };
  const step = {
    location: { group_key: null }, step: { kind: "RecordedAction" },
    observation: { kind: "Accepted" }, before: 0, after: 1, passed: true,
  };
  const story = {
    story_id: "dinner", case_id: "original", passed: true,
    initial: [initial], final: [{ ...initial, state: 1 }], steps: [step],
    states: [state(1, 10000), state(3, 8000)],
    focus: { group_key: null, event: 1, member_id: 3 },
  };
  const control = { ...story, case_id: "other", states: [state(1, 10000), state(3, 10000)] };
  const evidence = { stories: [story, control] };
  const at = { story: "original", group: null, circle: "Home", position: 1, member: { id: "3", name: "Cy" } };
  const page = { at, reference: { ...at, story: "other" }, expense: "dinner" };
  const stop = model.chapterView(evidence, at).stops[1];
  const bills = model.receiptBills(evidence, page, stop);
  assert.equal(bills.receipt.charge, 10000);
  assert.equal(bills.previous.paid_by[1], 10000);
  assert.equal(bills.current.charge, 8000);
  assert.equal(model.samePayers(bills.current, bills.receipt), true);
  assert.equal(model.samePayers(bills.previous, bills.receipt), false);
  const empty = { expenses: {} };
  assert.equal(model.receiptBills(evidence, page, { ...stop, before: empty }).previous, null);
  assert.equal(model.receiptBills(evidence, page, { ...stop, state: empty }), null);
  assert.equal(model.receiptBills(evidence, { ...page, expense: "constructor" }, stop), null);
  assert.equal(model.receiptBills(evidence, { ...page, reference: { ...at, story: "gone" } }, stop), null);
});

test("a shared receipt distinguishes different contributions and people with the same name", () => {
  const names = { 1: "Jo", 2: "Jo", 3: "Maya" };
  const bill = paid_by => ({ names, paid_by });
  assert.equal(model.samePayers(bill({ 1: 10 }), bill({ 2: 10 })), false);
  assert.equal(model.samePayers(bill({ 1: 10, 3: 90 }), bill({ 1: 11, 3: 89 })), false);
  assert.equal(model.samePayers(bill({ 1: 10, 3: 90 }), bill({ 3: 90, 1: 10 })), true);
});

test("resume a different replay case while retaining the chapter, only for the same revision", () => {
  const state = { version: "now", index: 2, replay: { story: "control", position: 4 } };
  const saved = { privateContent: state };
  assert.equal(model.chapterBookmark(saved, "now", 3), state);
  for (const change of [{ version: "old" }, { index: 3 }, { index: -1 }, { index: "1" }]) {
    const restored = model.chapterBookmark({ privateContent: { ...state, ...change } }, "now", 3);
    assert.equal(restored.index, 0);
    assert.equal(restored.replay, null);
  }
});
