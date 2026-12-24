import assert from "node:assert/strict";
import { test } from "node:test";
import { Controller, openingWant, wantOrder, windowOf } from "./controller.js";
import { DEFAULT_PRESET, PRESETS, choosePreset, presetOf } from "./presets.js";
import { SERIES, trace } from "../../lab/view-dk/trace.mjs";

const q = (s) => new URLSearchParams(s);
const store = (kept = {}) => ({ getItem: (k) => kept[k] ?? null, setItem: (k, v) => (kept[k] = v) });

/** No link and no choice is nearby; `?preset=` names any of the four. */
test("a link names its preset, else the default", () => {
  assert.equal(presetOf(q(""), store()).name, DEFAULT_PRESET);
  assert.equal(DEFAULT_PRESET, "nearby");
  for (const name of Object.keys(PRESETS)) assert.equal(presetOf(q(`preset=${name}`), store()).name, name);
});

/** A link with a retired name of a preset (`?fill=`, `?window=`), whatever its value and beside `?preset=` or not, or a name not in the table, is refused by name: never silently the default. */
test("a retired link name, or an unknown preset, is refused", () => {
  for (const [link, name] of [["fill=0", "fill"], ["window=v0", "window"], ["fill=1", "fill"], ["window=release", "window"], ["preset=nearby&fill=0", "fill"]]) {
    assert.throws(() => presetOf(q(link), store()), new RegExp(`refused: \\?${name} `), link);
  }
  assert.throws(() => presetOf(q("preset=fill"), store()), /refused: preset "fill"/);
  for (const old of ["window", "read-ahead"]) assert.throws(() => presetOf(q(`preset=${old}`), store()), new RegExp(`refused: preset "${old}"`));
});

/** The device's choice holds where the link names none; a link's preset wins over it; an unknown or retired saved name, or a browser without storage, falls back to the default. */
test("the device's choice is kept, under the link's", () => {
  const kept = store();
  choosePreset("whole-series", kept);
  assert.equal(presetOf(q(""), kept).name, "whole-series");
  assert.equal(presetOf(q("preset=on-demand"), kept).name, "on-demand");
  for (const old of ["turbo", "window", "read-ahead"]) assert.equal(presetOf(q(""), store({ "wt-pacs.data-usage": old })).name, DEFAULT_PRESET);
  const refusing = { getItem() { throw new Error("denied"); }, setItem() { throw new Error("denied"); } };
  choosePreset("wider", refusing);
  assert.equal(presetOf(q(""), refusing).name, DEFAULT_PRESET);
});

/** The setting lists the four in order of data used, each with its line. */
test("the presets in order of data used", () => {
  assert.deepEqual(Object.keys(PRESETS), ["on-demand", "nearby", "wider", "whole-series"]);
  for (const { says } of Object.values(PRESETS)) assert.match(says, /^[A-Z][^:]+: .+[^.]$/);
});

/**
 * One order, every preset a cut of it: at each step of the scripted session (lab/view-dk/trace.mjs) the want the store is
 * sent is wantOrder's from the frame shown, the reader's direction (two steps agreeing, kept until two agree the other
 * way) and, after a step against the one before, the frames last decoded first; windowOf's part of it is decoded (not rounded
 * to a keyframe after a one-step turn), and the rest is sent only where a keep part runs. Mutants: lab/view-dk/mutants.txt.
 */
test("every preset cuts the one order", async () => {
  for (const [name, preset] of Object.entries(PRESETS)) {
    const make = (meta, budget, emit) => new Controller({ meta, ...preset, budget, emit, size: { width: 1, height: 1, dpr: 1 }, paint: async () => ({}) });
    for (const s of SERIES) {
      const at = `${name} · ${s.name}`;
      const keeps = preset.keepMs > 0 && s.budget < s.n;
      const cut = (order, g, toward) => windowOf(order, Math.min(preset.decode, s.budget), g, toward);
      const log = await trace({ make, opening: (n, w, g) => openingWant(n, preset, w, g) }, s);
      const first = cut(wantOrder(0, s.n), s.g, 0);
      assert.equal(log[0], `open ${preset.keepMs > 0 ? "none" : first.order.slice(0, first.decode).join()}`, at);
      let [current, last, toward, turned, held] = [0, 0, 0, true, new Set()];
      for (const line of log.slice(1)) {
        const [kind, rest] = [line.slice(0, line.indexOf(" ")), line.slice(line.indexOf(" ") + 1)];
        if (kind === "show") {
          const step = Number(rest) - current;
          const sign = Math.sign(step);
          if (sign) [turned, toward, last] = [sign !== last && Math.abs(step) === 1, sign === last ? sign : toward, sign];
          current = Number(rest);
        }
        if (kind !== "want") continue;
        const [sent, d] = rest.split(" | ");
        const { order, decode } = cut(wantOrder(current, s.n, toward, turned ? held : new Set()), turned ? 1 : s.g, toward);
        assert.equal(Number(d), decode, `${at} at ${current}: decoded`);
        assert.equal(sent, (keeps ? order : order.slice(0, decode)).join(), `${at} at ${current}`);
        held = new Set(order.slice(0, decode));
      }
    }
  }
});
