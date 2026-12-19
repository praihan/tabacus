// Exercise navigation policy and the host boundary without Chromium.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

function load(asset) {
  const context = { TextEncoder, window: {} };
  const path = join(__dirname, "../assets", asset);
  runInNewContext(readFileSync(path, "utf8"), context, { filename: path });
  return context;
}

const navigation = load("navigation.js");
const bookmarks = load("bookmarks.js");

test("use both the Circle and the raw member identity when following a menu change", () => {
  const group = {
    circle: 0, name: "House", group: null, position: 3, focus: null, end: 3,
    member: "m2", section: "expenses", people: [
      { id: "1", name: "Maya", token: "m1" }, { id: "2", name: "Jo", token: "m2" },
    ],
  };
  const from = { index: 0, initial: 0, circles: [group] };
  const at = { ...navigation.startAt(from), member: "m1", position: 1, section: "payments" };
  function switchTo(changes, current = at) {
    const to = { index: 1, initial: 0, circles: [{ ...group, ...changes }] };
    return navigation.switchCase([from, to], current, 1);
  }
  assert.equal(switchTo({}).member, "m1");
  assert.equal(switchTo({ people: [{ id: "1", name: "Jo", token: "m1" }] }).member, "m2");
  assert.equal(switchTo({}, { ...at, member: "group" }).member, "group");
  for (const mismatch of [{ group: "home" }, { name: "Office" }]) {
    const next = switchTo(mismatch);
    assert.equal(next.position, 3);
    assert.equal(next.member, "m2");
    assert.equal(next.section, "payments");
  }
});

test("a unique case accepts both legacy forms even after the duplicate disappears", () => {
  const item = { key: "b", label: "Second", alias: '["b", "Second", 1]' };
  const viewer = { cases: [item], source: "review" };
  for (const story of [item.key, item.alias]) {
    assert.equal(bookmarks.bookmarkedCase(viewer, { source: "review", story }), item);
    assert.equal(bookmarks.bookmarkedCase(viewer, { source: "other", story }), null);
  }
  const stale = { source: "review", story: '["b", "Second", 2]' };
  assert.equal(bookmarks.bookmarkedCase(viewer, stale), null);
});

test("only legacy bookmarks can reopen receipts without a matching revision", () => {
  const group = { end: 3, focus: 2, hasInterpretation: true };
  const old = { position: 2, disclosed: [2], expanded: true, rows: [0] };
  const legacy = bookmarks.savedDisclosures(old, "current", group);
  assert.equal(legacy.expanded, true);
  assert.equal(legacy.disclosed[0], 2);
  assert.equal(legacy.rows.length, 0);
  for (const version of ["earlier", null, false]) {
    const stale = bookmarks.savedDisclosures({ ...old, version, inspector: true }, "current", group);
    assert.equal(stale.inspector, true);
    assert.equal(stale.expanded, false);
    assert.equal(stale.disclosed.length, 0);
    assert.equal(stale.rows.length, 0);
  }
});

test("only save when the entire UTF-8 snapshot is strictly smaller than 16 KiB", async () => {
  const sizes = [];
  const size = value => Buffer.byteLength(JSON.stringify(value), "utf8");
  bookmarks.window.openai = { setWidgetState(value) { sizes.push(size(value)); } };
  for (const bytes of [16383, 16384, 16385]) {
    const state = { modelContent: { event: "🧾" }, privateContent: { source: "" } };
    state.privateContent.source = "x".repeat(bytes - size(state));
    assert.equal(size(state), bytes);
    await bookmarks.saveBookmark(state);
  }
  assert.deepEqual(sizes, [16383]);
  delete bookmarks.window.openai;
});
