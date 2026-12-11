// What each data usage preset asks for on a scripted session: node lab/view-dk/trace.mjs [client/view dir] [--old]. client/view/presets.test.mjs
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";

/** The series the trace runs on: a clip its memory window holds, a series it does not, one in groups, a DBT-sized one. */
export const SERIES = [
  { name: "fits n64 g1", n: 64, g: 1, budget: 1024 },
  { name: "n64 g1 w16", n: 64, g: 1, budget: 16 },
  { name: "n50 g8 w16", n: 50, g: 8, budget: 16 },
  { name: "n120 g1 w27", n: 120, g: 1, budget: 27 },
];

const info = { width: 1, height: 1, bits: 8, components: 1, signed: false, min: 0, max: 0, exact: null, stamps: {} };

/**
 * One preset's trace on series `s`: the opening want, then for each step of an open, steps both ways, two far jumps and
 * frames arriving, the frame shown, the want the store is sent (order | decodeFirst) and each progress event (have/total, fill timed).
 * `make(meta, budget)` builds the controller, `opening(n, w, g)` the page's first want.
 */
export async function trace({ make, opening }, s) {
  const log = [`open ${opening(s.n, s.budget, s.g)?.join() ?? "none"}`];
  const c = make({ frameCount: s.n, width: 1, height: 1, ...(s.g > 1 && { codec: "av1", lossy: { g: s.g } }) }, s.budget, (type, e) => {
    if (type === "progress") log.push(`progress ${e.have}/${e.total}${e.fillMs === null ? "" : " filled"}`);
  });
  const want = c.store.want.bind(c.store);
  c.store.want = (order, d) => (log.push(`want ${order.join()} | ${d}`), want(order, d));
  const arrive = (i) => c.take({ frameIndex: i, info: { ...info, pixels: new Uint8Array(1).buffer } });
  const steps = [0, 1, 2, 3, 4, 5, 4, 3, 2, s.n - 10, s.n - 9, s.n - 8, 3];
  for (const [k, i] of steps.entries()) {
    log.push(`show ${i}`);
    c.show(i);
    if (k === 0 || k === 9) for (const j of [i, i + 1, i + 2, i - 1].filter((j) => j >= 0 && j < s.n)) arrive(j);
  }
  return log;
}

/** The controller of the release before the presets: fillMode and keepAhead. */
const oldArms = {
  "on-demand": { fillMode: false },
  window: { fillMode: true },
  "read-ahead": { fillMode: true, keepAhead: true },
};

async function main() {
  const dir = resolve(process.argv[2] ?? "client/view");
  const old = process.argv.includes("--old");
  const { Controller, wantFrom, openingWant } = await import(pathToFileURL(`${dir}/controller.js`));
  const arms = old ? oldArms : (await import(pathToFileURL(`${dir}/presets.js`))).PRESETS;
  for (const [name, arm] of Object.entries(arms)) {
    const make = (meta, budget, emit) => new Controller({ meta, ...arm, budget, emit, size: { width: 1, height: 1, dpr: 1 }, paint: async () => ({}) });
    const opening = old ? (n, w, g) => (arm.keepAhead ? undefined : wantFrom(0, n, arm.fillMode, w, g)) : (n, w, g) => openingWant(n, arm, w, g);
    for (const s of SERIES) console.log(`${name} · ${s.name}\n${(await trace({ make, opening }, s)).join("\n")}`);
  }
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) await main();
