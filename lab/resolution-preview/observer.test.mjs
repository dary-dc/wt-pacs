import assert from "node:assert/strict";
import { test } from "node:test";
import { OBSERVER } from "./observer.mjs";

function page() {
  let replies = null;
  globalThis.Worker = class { set onmessage(h) { replies = h; } postMessage() {} };
  globalThis.document = { getElementById: () => null, hidden: false };
  globalThis.MutationObserver = class { observe() {} };
  const listeners = {};
  globalThis.addEventListener = (type, f) => { listeners[type] = f; };
  const intervals = [];
  globalThis.setInterval = (f) => intervals.push(f);
  OBSERVER();
  return { lab: globalThis.__lab, replies: () => replies, listeners };
}

/** Viewable is the first poll, after the first picture, at which frames 0 .. w-1 are all held: w - 1 held ahead of frame 0. */
test("viewable waits for the whole pinned set, after the first picture", () => {
  const { lab } = page();
  lab.w = 4;
  lab.reply({ decodedAhead: 3, arrivals: { bytes: 10 } });
  assert.equal(lab.seen.viewable, undefined, "not before the first picture");
  lab.seen.first = 1;
  lab.reply({ decodedAhead: 2, arrivals: { bytes: 20 } });
  assert.equal(lab.seen.viewable, undefined, "three of four frames held is not viewable");
  lab.reply({ decodedAhead: 3, arrivals: { bytes: 30 } });
  assert.notEqual(lab.seen.viewable, undefined);
  assert.equal(lab.bytes, 30);
  assert.equal(lab.polls, 3);
  const last = lab.lastByte;
  lab.reply({ decodedAhead: 3, arrivals: { bytes: 30 } });
  assert.equal(lab.lastByte, last, "the last byte moves only when bytes arrive");
  assert.ok(lab.firstByte <= last);
});

/** The lab's replies never reach the page's handler; the page's own do. */
test("the lab's replies are kept from the page", () => {
  const { lab, replies } = page();
  const w = new globalThis.Worker("/client/view/view-worker.js");
  assert.equal(lab.worker, w);
  const seen = [];
  w.onmessage = (e) => seen.push(e.data.id);
  replies()({ data: { kind: "reply", id: 1e9 + 5, value: { decodedAhead: 0 } } });
  replies()({ data: { kind: "reply", id: 7 } });
  replies()({ data: { kind: "event", type: "shown" } });
  assert.deepEqual(seen, [7, undefined]);
  assert.equal(lab.polls, 1);
});

/** A load whose page was hidden at any moment is marked, so the summary can leave it out of its medians. */
test("a hidden page marks the load", () => {
  const { lab, listeners } = page();
  listeners.visibilitychange();
  assert.equal(lab.hidden, undefined, "visible still");
  globalThis.document.hidden = true;
  listeners.visibilitychange();
  assert.equal(lab.hidden, true);
});
