// Exercise navigation policy without Chromium.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const { runInNewContext } = require("node:vm");

function load(asset) {
  const context = {};
  const path = join(__dirname, "../assets", asset);
  runInNewContext(readFileSync(path, "utf8"), context, { filename: path });
  return context;
}

const navigation = load("navigation.js");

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

test("Compare follows the target focus but keeps the inspected perspective", () => {
  const group = {
    circle: 0, name: "Club", group: null, position: 3, focus: 3, end: 4,
    member: "m1", section: "expenses", people: [
      { name: "Ana", token: "m1" }, { name: "Cy", token: "m3" },
    ],
  };
  const from = { index: 0, initial: 0, circles: [group] };
  const to = { index: 1, initial: 0, circles: [{ ...group, focus: 2, position: 2 }] };
  const at = { ...navigation.startAt(from), member: "m3", section: "payments" };
  const next = navigation.switchCase([from, to], at, 1, true);
  assert.equal(next.position, 2);
  assert.equal(next.member, "m3");
  assert.equal(next.section, "payments");
  assert.equal(navigation.switchCase([from, to], next, 0, true).position, 3);
});

test("a chapter destination must match its exact run, Circle, event and member", () => {
  const circle = { circle: 0, end: 3, people: [{ token: "m1" }] };
  const runs = [{ index: 0, initial: 0, circles: [circle] }];
  const page = { case: "0", circle: "0", position: "2", member: "m1" };
  const anchor = "0/0/2/m1";
  assert.equal(navigation.chapterSelection(runs, page, anchor).position, 2);
  for (const bad of [{ case: "1" }, { circle: "1" }, { position: "3" }, { member: "m2" }]) {
    assert.equal(navigation.chapterSelection(runs, { ...page, ...bad }, anchor), null);
  }
  assert.equal(navigation.chapterSelection(runs, { ...page, position: "4" }, "0/0/4/m1"), null);
});
