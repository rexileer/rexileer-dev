import { test } from "node:test";
import assert from "node:assert/strict";
import { checkSlot, nearestSlot, validStartWindow, SAMPLE, SHORT_WINDOW } from "../backend/core/dispatch_assets/dispatch.mjs";

test("11:00 conflicts with the earliest arrival", () => {
  const result = checkSlot(660);
  assert.equal(result.earliest, 690);
  assert.equal(result.ok, false);
  assert.deepEqual(result.issues, ["travel-in"]);
});

test("12:00 fits with 45 minutes remaining before the following visit", () => {
  const { ok, end, nextArrival, reserve } = checkSlot(720);
  assert.deepEqual([ok, end, nextArrival, reserve], [true, 810, 855, 45]);
});

test("13:15 misses both the closing time and the following visit", () => {
  const { end, nextArrival, reserve, issues } = checkSlot(795);
  assert.deepEqual([end, nextArrival, reserve], [885, 930, -30]);
  assert.deepEqual(issues, ["closes", "travel-out"]);
});

test("boundaries are inclusive", () => {
  assert.equal(checkSlot(690, { ...SAMPLE, opens: 690 }).ok, true);
  assert.equal(checkSlot(750, { ...SAMPLE, nextStarts: 885 }).ok, true);
  assert.equal(checkSlot(751, { ...SAMPLE, nextStarts: 885 }).ok, false);
});

test("nearest suggestion handles changed times and invalid inputs", () => {
  assert.equal(nearestSlot(660), 720);
  assert.equal(nearestSlot(795), 720);
  assert.equal(nearestSlot(720, SAMPLE, [690, 750]), 690);
  assert.equal(nearestSlot(660, { ...SAMPLE, inbound: 300 }), null);
  assert.equal(nearestSlot(NaN), null);
  for (const invalid of [-1, 660.5, 1440, "720"]) assert.equal(checkSlot(invalid), null);
});

test("shorter window has no feasible start, including times not shown as choices", () => {
  assert.deepEqual(validStartWindow(), { first: 690, last: 750, possible: true });
  assert.deepEqual(validStartWindow(SHORT_WINDOW), { first: 690, last: 675, possible: false });
  assert.equal(nearestSlot(720, SHORT_WINDOW), null);
  for (let time = SHORT_WINDOW.opens; time <= SHORT_WINDOW.closes; time += 1) {
    assert.equal(checkSlot(time, SHORT_WINDOW).ok, false);
  }
});
