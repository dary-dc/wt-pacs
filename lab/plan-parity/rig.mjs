// node lab/plan-parity/rig.mjs [--probe PATH] [--out PATH] [--expect PATH]: both plans over one stand-in downloader, case by case.
// docs/native/evidence/plan-parity.md §2
import { spawn } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { Controller } from "../../client/view/controller.js";
import { PRESETS } from "../../client/view/presets.js";

const here = (p) => new URL(p, import.meta.url).pathname;
const arg = (name, fallback) => {
  const at = process.argv.indexOf(name);
  return at < 0 ? fallback : process.argv[at + 1];
};
const settle = () => new Promise((r) => setImmediate(r));

/** The release's planner: the controller and its frame store, a recording paint, the store's misses caught where its downloader would get them. */
class BrowserPlan {
  painted = [];
  sent = null;
  constructor({ frames, budget, preset }) {
    const { decode, keepMs } = PRESETS[preset];
    this.c = new Controller({ meta: { frameCount: frames }, decode, keepMs, budget, emit: () => {}, size: { width: 1, height: 1, dpr: 1 }, paint: (f) => (f && this.painted.push(f.info.i), { drawn: 0 }) });
    this.c.store.downloader = { want: (misses) => (this.sent = [...misses]) };
  }
  async answer() {
    await settle();
    const r = { want: this.sent, shown: this.painted.splice(0), current: this.c.current };
    this.sent = null;
    return r;
  }
  open() {
    this.c.show(0);
    return this.answer();
  }
  /** As viewer.js's keys do: the current frame plus one, which the controller wraps. */
  step(by) {
    this.c.show(this.c.current + by);
    return this.answer();
  }
  jump(i) {
    this.c.show(i);
    return this.answer();
  }
  arrive(i) {
    this.c.take({ frameIndex: i, info: { i, pixels: new ArrayBuffer(2), width: 1, height: 1, bits: 16, components: 1, signed: false, min: 0, max: 1, exact: true, stamps: {} } });
    return this.answer();
  }
  close() {}
}

/** The Rust client's plan, `plan-probe` over a pipe; its window has no jump, so a jump is the one step that lands there. */
class RustPlan {
  #lines;
  #proc;
  current = 0;
  constructor({ frames, budget }, probe) {
    this.#proc = spawn(probe, [], { stdio: ["pipe", "pipe", "inherit"] });
    this.#lines = createInterface({ input: this.#proc.stdout })[Symbol.asyncIterator]();
    this.opening = { open: { count: frames, frameBytes: 64, budgetFrames: budget } };
  }
  async #send(m) {
    this.#proc.stdin.write(JSON.stringify(m) + "\n");
    const { value } = await this.#lines.next();
    const r = JSON.parse(value);
    this.current = r.current;
    return { want: r.want, shown: r.shown === null ? [] : [r.shown], current: r.current };
  }
  open() {
    return this.#send(this.opening);
  }
  step(by) {
    return this.#send({ step: by });
  }
  jump(i) {
    return this.#send({ step: i - this.current });
  }
  arrive(i) {
    return this.#send({ arrive: i });
  }
  close() {
    this.#proc.stdin.end();
  }
}

/** A case's gestures in time order, each scroll unrolled into its steps. */
function gesturesOf(events) {
  const out = [];
  for (const e of events) {
    if (!e.scroll) out.push(e);
    else for (let k = 0; k < e.scroll.times; k++) out.push({ at: e.at + k * e.scroll.every, step: e.scroll.by });
  }
  return out.sort((a, b) => a.at - b.at);
}

/**
 * One case through one plan. The stand-in downloader asks the want's frames in its order, `depth` at a time, each arriving
 * `latencyMs` after its ask; a replacing want leaves the asks in flight to land; a lost link loses them and asks nothing
 * until it is back. An arrival due at a gesture's time lands first.
 */
async function run(plan, c) {
  const asked = [];
  const shown = [];
  const inFlight = new Map();
  const delivered = new Set();
  let want = [];
  let up = true;
  let t = 0;
  const pump = () => {
    if (!up) return;
    for (const i of want) {
      if (inFlight.size >= c.depth) break;
      if (inFlight.has(i) || delivered.has(i)) continue;
      inFlight.set(i, t + c.latencyMs);
      asked.push(i);
    }
  };
  const apply = (r) => {
    if (r.want) {
      want = r.want;
      delivered.clear();
    }
    for (const i of r.shown) shown.push({ at: t, i });
    pump();
  };
  apply(await plan.open());
  const gestures = gesturesOf(c.events);
  for (;;) {
    const next = [...inFlight].reduce((a, b) => (a && a[1] <= b[1] ? a : b), null);
    const g = gestures[0];
    if (!next && !g) break;
    if (next && (!g || next[1] <= g.at)) {
      t = next[1];
      inFlight.delete(next[0]);
      delivered.add(next[0]);
      apply(await plan.arrive(next[0]));
      continue;
    }
    gestures.shift();
    t = g.at;
    if (g.lose) {
      up = false;
      inFlight.clear();
    } else if (g.back) {
      up = true;
      pump();
    } else apply(await (g.jump !== undefined ? plan.jump(g.jump) : plan.step(g.step)));
  }
  plan.close();
  return { asked, shown };
}

const firstDifference = (a, b, same) => {
  const k = a.findIndex((x, i) => i >= b.length || !same(x, b[i]));
  return k >= 0 ? k : a.length === b.length ? null : a.length;
};

const probe = arg("--probe", here("../../target/debug/plan-probe"));
const { defaults, cases } = JSON.parse(readFileSync(here("gestures.json"), "utf8"));
const rows = [];
for (const raw of cases) {
  const c = { ...defaults, ...raw };
  const browser = await run(new BrowserPlan(c), c);
  const rust = await run(new RustPlan(c, probe), c);
  const askedAt = firstDifference(browser.asked, rust.asked, (x, y) => x === y);
  const shownAt = firstDifference(browser.shown, rust.shown, (x, y) => x.i === y.i && x.at === y.at);
  rows.push({ name: c.name, case: c, browser, rust, askedFirstDiffers: askedAt, shownFirstDiffers: shownAt });
  const say = (k, list) => (k === null ? "same" : `differs at ${k} (browser ${JSON.stringify(list.b.slice(k, k + 6))}, rust ${JSON.stringify(list.r.slice(k, k + 6))})`);
  console.log(`${c.name}: asked ${say(askedAt, { b: browser.asked, r: rust.asked })}; shown ${say(shownAt, { b: browser.shown.map((s) => s.i), r: rust.shown.map((s) => s.i) })}`);
}
const out = arg("--out");
if (out) writeFileSync(out, JSON.stringify(rows, null, 1) + "\n");
const expect = arg("--expect");
if (expect) {
  const was = JSON.parse(readFileSync(expect, "utf8"));
  const key = (r) => JSON.stringify([r.name, r.browser, r.rust]);
  const moved = rows.filter((r, k) => !was[k] || key(r) !== key(was[k])).map((r) => r.name);
  if (moved.length) {
    console.error(`FAIL the plans' lists moved from ${expect}: ${moved.join("; ")}`);
    process.exit(1);
  }
  console.log(`every case's lists as in ${expect}`);
}
