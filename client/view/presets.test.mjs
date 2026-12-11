import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { test } from "node:test";
import { Controller, openingWant } from "./controller.js";
import { DEFAULT_PRESET, PRESETS, choosePreset, presetOf } from "./presets.js";
import { SERIES, trace } from "../../lab/view-dk/trace.mjs";

const q = (s) => new URLSearchParams(s);
const store = (kept = {}) => ({ getItem: (k) => kept[k] ?? null, setItem: (k, v) => (kept[k] = v) });

/** No link and no choice is the window; `?preset=` names any of the four; the lab's two links are aliases. */
test("a link names its preset, else the default", () => {
  assert.equal(presetOf(q(""), store()).name, DEFAULT_PRESET);
  assert.equal(DEFAULT_PRESET, "window");
  for (const name of Object.keys(PRESETS)) assert.equal(presetOf(q(`preset=${name}`), store()).name, name);
  assert.equal(presetOf(q("fill=0"), store()).name, "on-demand");
  assert.equal(presetOf(q("window=v0"), store()).name, "read-ahead");
  assert.equal(presetOf(q("fill=1&window=release"), store()).name, "window");
});

/** Two presets named at once, or a name not in the table, is refused by name. */
test("two presets, or an unknown one, are refused", () => {
  assert.throws(() => presetOf(q("window=v0&fill=0"), store()), /refused: on-demand and read-ahead/);
  assert.throws(() => presetOf(q("preset=window&fill=0"), store()), /refused: window and on-demand/);
  assert.throws(() => presetOf(q("preset=fill"), store()), /refused: preset "fill"/);
});

/** The device's choice holds where the link names none; a link's preset wins over it; a browser without storage falls back to the default. */
test("the device's choice is kept, under the link's", () => {
  const kept = store();
  choosePreset("whole-series", kept);
  assert.equal(presetOf(q(""), kept).name, "whole-series");
  assert.equal(presetOf(q("fill=0"), kept).name, "on-demand");
  assert.equal(presetOf(q(""), store({ "wt-pacs.data-usage": "turbo" })).name, DEFAULT_PRESET);
  const refusing = { getItem() { throw new Error("denied"); }, setItem() { throw new Error("denied"); } };
  choosePreset("read-ahead", refusing);
  assert.equal(presetOf(q(""), refusing).name, DEFAULT_PRESET);
});

/** The setting lists the four in order of data used, each with its line. */
test("the presets in order of data used", () => {
  assert.deepEqual(Object.keys(PRESETS), ["on-demand", "window", "read-ahead", "whole-series"]);
  for (const { says } of Object.values(PRESETS)) assert.match(says, /^[A-Z][^:]+: .+[^.]$/);
});

/**
 * Today's three behaviours unchanged: each preset's trace (the opening want, every want the store is sent and every
 * progress event, lab/view-dk/trace.mjs) digests to the one the release recorded under `?fill=0`, no switch and
 * `?window=v0` (claude/release-v0 62a084283, `trace.mjs <its client/view> --old`); the whole series asks what read-ahead
 * asks, its difference being the downloader's. Mutants: the keep part not clamped to a series the window holds; D = 1 as the nearest set.
 */
test("every preset asks what today's switch asked", async () => {
  const released = {
    "on-demand · fits n64 g1": "7f20366bf4ccd041",
    "on-demand · n64 g1 w16": "41ff1a818561f382",
    "on-demand · n50 g8 w16": "fe7d9cf552e190f9",
    "on-demand · n120 g1 w27": "9df82ca76cd25cfb",
    "window · fits n64 g1": "98bea22de4314d60",
    "window · n64 g1 w16": "bddb20f570554938",
    "window · n50 g8 w16": "c0149b7f3639bd67",
    "window · n120 g1 w27": "fe427024a6b7a41f",
    "read-ahead · fits n64 g1": "d322d022e80b40b1",
    "read-ahead · n64 g1 w16": "e1f5ff6bdea3574f",
    "read-ahead · n50 g8 w16": "b6d8cee410dcede2",
    "read-ahead · n120 g1 w27": "400a288af6ee4476",
  };
  const digest = (log) => createHash("sha256").update(log.join("\n")).digest("hex").slice(0, 16);
  for (const [name, preset] of Object.entries(PRESETS)) {
    const make = (meta, budget, emit) => new Controller({ meta, ...preset, budget, emit, size: { width: 1, height: 1, dpr: 1 }, paint: async () => ({}) });
    const opening = (n, w, g) => openingWant(n, preset, w, g);
    for (const s of SERIES) {
      const got = digest(await trace({ make, opening }, s));
      assert.equal(got, released[`${name === "whole-series" ? "read-ahead" : name} · ${s.name}`], `${name} · ${s.name}`);
    }
  }
});
