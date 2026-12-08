// node client/viewer/fullscreen.test.mjs — the full-screen control: the whole page, by the browser's own API, and the control follows however it is left.
import assert from "node:assert/strict";
import { fullScreenOn } from "./fullscreen.js";

/** A document with the Fullscreen API's four members, `enabled` its `fullscreenEnabled`; `asked` lists what the page asked of it. */
function documentOf(enabled, { refuse = false } = {}) {
  const listeners = [];
  const doc = {
    fullscreenEnabled: enabled,
    fullscreenElement: null,
    asked: [],
    documentElement: {
      requestFullscreen(options) {
        doc.asked.push(["enter", options]);
        if (refuse) return Promise.reject(new TypeError("no transient activation"));
        doc.fullscreenElement = doc.documentElement;
        listeners.forEach((f) => f());
        return Promise.resolve();
      },
    },
    exitFullscreen() {
      doc.asked.push(["exit"]);
      doc.leave();
      return Promise.resolve();
    },
    /** The browser's own way out: Escape, the back gesture. */
    leave() {
      doc.fullscreenElement = null;
      listeners.forEach((f) => f());
    },
    addEventListener: (type, f) => type === "fullscreenchange" && listeners.push(f),
  };
  return doc;
}
const buttonOf = () => ({ hidden: false, title: "", attributes: {}, setAttribute(k, v) { this.attributes[k] = v; } });

/** Where the browser offers no full screen (an iPhone's Safari), the control is hidden and the key asks nothing. */
{
  const doc = documentOf(false);
  const button = buttonOf();
  const toggle = fullScreenOn(button, doc);
  assert.equal(button.hidden, true);
  await toggle();
  assert.deepEqual(doc.asked, []);
}

/** A press puts the whole page, not the canvas, in full screen with the browser's bars hidden; a second press leaves it. */
{
  const doc = documentOf(true);
  const button = buttonOf();
  const toggle = fullScreenOn(button, doc);
  assert.equal(button.hidden, false);
  assert.equal(button.attributes["aria-pressed"], "false");
  await toggle();
  assert.deepEqual(doc.asked, [["enter", { navigationUI: "hide" }]]);
  assert.equal(doc.fullscreenElement, doc.documentElement);
  assert.equal(button.attributes["aria-pressed"], "true");
  assert.match(button.title, /leave/i);
  await toggle();
  assert.deepEqual(doc.asked.at(-1), ["exit"]);
  assert.equal(button.attributes["aria-pressed"], "false");
}

/** Left by the browser's own way, the control reads so, and the next press enters again rather than asking to leave. */
{
  const doc = documentOf(true);
  const button = buttonOf();
  const toggle = fullScreenOn(button, doc);
  await toggle();
  doc.leave();
  assert.equal(button.attributes["aria-pressed"], "false");
  await toggle();
  assert.deepEqual(doc.asked.map(([k]) => k), ["enter", "enter"]);
}

/** A request the browser refuses leaves the page as it was and raises nothing. */
{
  const doc = documentOf(true, { refuse: true });
  const button = buttonOf();
  const toggle = fullScreenOn(button, doc);
  await toggle();
  assert.equal(doc.fullscreenElement, null);
  assert.equal(button.attributes["aria-pressed"], "false");
}
/** The button itself is wired: its press enters full screen, not only the toggle the key calls. */
{
  const doc = documentOf(true);
  const button = buttonOf();
  fullScreenOn(button, doc);
  await button.onclick();
  assert.deepEqual(doc.asked, [["enter", { navigationUI: "hide" }]]);
}

console.log("fullscreen: ok");
