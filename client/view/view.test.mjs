// node client/view/view.test.mjs — the view's page half, with stand-in workers: what reaches the page, and when something fails.
import assert from "node:assert/strict";
import { View } from "./view.js";

const tests = [];
const test = (name, fn) => tests.push([name, fn]);

const made = [];
globalThis.Worker = class {
  constructor(url) {
    this.url = String(url);
    this.sent = [];
    made.push(this);
  }
  postMessage(m) {
    this.sent.push(m);
  }
  terminate() {
    this.terminated = true;
  }
};
const canvas = { transferControlToOffscreen: () => ({}) };
globalThis.crossOriginIsolated = true;

/** A view on the page, every event it emits recorded, and its stand-in worker. */
function rig() {
  made.length = 0;
  const events = [];
  const view = new View(View.boot(), canvas, { meta: { frameCount: 3 }, decode: Infinity, size: {}, emit: (type, e) => events.push([type, e]) });
  return { view, worker: made[0], events, failures: () => events.filter(([t]) => t === "failed").map(([, e]) => `${e.scope}: ${e.reason}`) };
}

/** Each scope the view worker reports reaches the page by name, unchanged. */
test("each failed scope reaches the page by name", () => {
  const { worker, failures } = rig();
  for (const scope of ["frame", "series", "cache", "worker"]) worker.onmessage({ data: { kind: "event", type: "failed", scope, reason: `a ${scope} failure` } });
  assert.deepEqual(failures(), ["frame: a frame failure", "series: a series failure", "cache: a cache failure", "worker: a worker failure"]);
});

/** After start, the view worker's error is fatal: said once as the worker's, the worker ended, every waiting and later call refused. */
test("a view worker error after start is fatal and shown", async () => {
  const { view, worker, failures } = rig();
  worker.onmessage({ data: { kind: "event", type: "renderer", renderer: "stand-in" } });
  const waiting = view.repaint();
  worker.onerror({ message: "boom" });
  worker.onerror({ message: "again" });
  assert.deepEqual(failures(), ["worker: the view worker failed: boom"]);
  assert.equal(worker.terminated, true);
  await assert.rejects(waiting, /the view worker failed: boom/);
  await assert.rejects(view.valueAt(0, 0), /the view worker failed: boom/);
});

/** The view worker's fatal error also ends the downloader the page started, so no session outlives the view. */
test("a fatal view worker error ends the page's downloader", () => {
  const { view, worker } = rig();
  view.connect("https://x.invalid/", "ab", {}, 0).catch(() => {});
  worker.onmessage({ data: { kind: "event", type: "renderer", renderer: "stand-in" } });
  worker.onerror({ message: "boom" });
  assert.equal(made.find((w) => /downloader/.test(w.url)).terminated, true);
});

/** A message from the view worker the page cannot read is fatal in the same way. */
test("a view worker messageerror is fatal and shown", async () => {
  const { view, worker, failures } = rig();
  worker.onmessageerror();
  assert.deepEqual(failures(), ["worker: a message from the view worker could not be read"]);
  assert.equal(worker.terminated, true);
  await assert.rejects(view.ledger(), /could not be read/);
});

/** A downloader that does not start is the series' failure. */
test("a downloader that does not load fails the series", async () => {
  const { view, failures } = rig();
  view.connect("https://x.invalid/", "ab", {}, 0).catch(() => {});
  made.find((w) => /downloader/.test(w.url)).onerror({ message: "" });
  await new Promise((r) => setTimeout(r));
  assert.deepEqual(failures(), ["series: the downloader did not start: its script did not load"]);
});

/** A downloader whose script does not load fails `connect` at once, rather than leaving it to the check's deadline. */
test("a downloader that does not load fails connect", async () => {
  const { view } = rig();
  const connecting = view.connect("https://x.invalid/", "ab", {}, 0);
  made.find((w) => /downloader/.test(w.url)).onerror({ message: "" });
  const hung = new Promise((resolve) => setTimeout(() => resolve("still waiting"), 50));
  await assert.rejects(Promise.race([connecting, hung]).then((v) => assert.fail(v)), /the downloader did not start: its script did not load/);
});

/** A lab's cine reaches the view worker as intents: its clock and schedule, the page's ticks, the pause. */
test("a lab's play, tick and pause are the view worker's intents", () => {
  const { view, worker } = rig();
  view.play(30, 1234.5, "posted");
  view.tick(1240, 1239);
  view.pause();
  assert.deepEqual(worker.sent.slice(-3), [
    { kind: "play", fps: 30, t0: 1234.5, source: "posted" },
    { kind: "tick", t: 1240, vsync: 1239 },
    { kind: "pause" },
  ]);
});

const downloader = () => made.find((w) => /downloader/.test(w.url));
const exactDownloader = () => made.filter((w) => /downloader/.test(w.url))[1];

/**
 * The page starts the main series' downloader with the first want and the series' cache, and dials, beside the
 * view worker's boot; the view worker is told what rode the start. The exact series' downloader is linked alone.
 */
test("the page starts and dials the downloader; the exact series' is the view worker's", async () => {
  const { view, worker } = rig();
  view.connect("https://x.invalid/", "ab", { firstWant: [0, 1, 2], cache: { key: "s", identity: "i" } }, 0);
  view.connectExact("https://y.invalid/", "cd", {});
  await new Promise((r) => setTimeout(r));
  const sent = downloader().sent;
  assert.deepEqual(sent.map((m) => m.kind), ["link", "start", "dial"]);
  assert.deepEqual(sent[1].config.want, [0, 1, 2]);
  assert.deepEqual(sent[1].config.cache, { key: "s", identity: "i" });
  assert.equal(sent[2].url, "https://x.invalid/");
  assert.deepEqual(worker.sent.find((m) => m.kind === "connect").sent, [0, 1, 2]);
  assert.deepEqual(exactDownloader().sent.map((m) => m.kind), ["link"]);
});

/** A downloader dialled before the view exists, as a dialling link's, is the one the view worker joins: no second is made, and the join carries only what the view worker uses. */
test("a downloader dialled before the view is the one joined", async () => {
  made.length = 0;
  const dialled = View.dial("https://x.invalid/id/61", "", { firstWant: [0, 1] });
  await new Promise((r) => setTimeout(r));
  assert.deepEqual(downloader().sent.map((m) => m.kind), ["link", "start", "dial"]);
  const booted = View.boot();
  const view = new View(booted, canvas, { meta: { frameCount: 3 }, decode: Infinity, size: {}, emit: () => {} });
  view.join(dialled, 7);
  assert.equal(made.filter((w) => /downloader/.test(w.url)).length, 1);
  const connect = booted.sent.find((m) => m.kind === "connect");
  assert.deepEqual(Object.keys(connect).sort(), ["id", "issuedAt", "kind", "port", "sent"]);
  assert.deepEqual(connect.sent, [0, 1]);
  assert.equal(connect.port, dialled.port);
  assert.equal(connect.issuedAt, 7);
});

/** The old call that passed a dialled downloader as `connect`'s fifth argument is refused by name, and dials no second downloader. */
test("connect refuses a dialled downloader and points at join", async () => {
  const dialled = View.dial("https://x.invalid/id/62", "", {});
  made.length = 0;
  const view = new View(View.boot(), canvas, { meta: { frameCount: 3 }, decode: Infinity, size: {}, emit: () => {} });
  const connecting = view.connect("https://x.invalid/id/62", "", {}, 7, dialled).then(() => "connected", (e) => e.message);
  assert.match(await Promise.race([connecting, new Promise((r) => setTimeout(() => r("still connecting"), 50))]), /view\.join\(dialled, issuedAt\)/);
  assert.equal(made.filter((w) => /downloader/.test(w.url)).length, 0);
});

/** The view worker's reply to a join, by the join's kind. */
const reply = (worker, kind, data) => worker.onmessage({ data: { id: worker.sent.find((m) => m.kind === kind).id, ...data } });

/** A connect or an exact connect the view worker refuses stops that downloader only; the other keeps running. */
for (const [failing, kept, failingDownloader, keptDownloader] of [["connect", "connectExact", downloader, exactDownloader], ["connectExact", "connect", exactDownloader, downloader]]) {
  test(`a failed ${failing} stops its downloader and not the other`, async () => {
    const { view, worker } = rig();
    const joins = { connect: view.connect("https://x.invalid/", "ab", {}, 0), connectExact: view.connectExact("https://y.invalid/", "cd", {}) };
    reply(worker, failing, { error: "no session" });
    reply(worker, kept, { value: undefined });
    await assert.rejects(joins[failing], /no session/);
    await joins[kept];
    assert.equal(failingDownloader().terminated, true);
    assert.equal(keptDownloader().terminated, undefined);
  });
}

/** A join that succeeds keeps its downloader running: the view worker reads from it from then on. */
test("joins that succeed keep their downloaders", async () => {
  const { view, worker } = rig();
  const joins = [view.connect("https://x.invalid/", "ab", {}, 0), view.connectExact("https://y.invalid/", "cd", {})];
  reply(worker, "connect", { value: undefined });
  reply(worker, "connectExact", { value: undefined });
  await Promise.all(joins);
  assert.equal(downloader().terminated, undefined);
  assert.equal(exactDownloader().terminated, undefined);
});

/** A configuration no downloader can start with is refused before any downloader Worker is made. */
test("an unstartable config makes no Worker", () => {
  made.length = 0;
  for (const [opts, said] of [[{ askdepth: 4 }, /unknown option "askdepth"/], [{ decoder: { codec: "vp9" } }, /unknown codec/], [{ groupLength: 4 }, /frameCount/]]) {
    assert.throws(() => View.dial("https://x.invalid/", "", opts), said);
  }
  assert.equal(made.length, 0);
});

/** The worker booted before the metadata is the one started, not a second. */
test("the booted view worker is the one started", () => {
  made.length = 0;
  const booted = View.boot();
  new View(booted, canvas, { meta: { frameCount: 3 }, decode: Infinity, size: {}, emit: () => {} });
  assert.equal(made.length, 1);
  assert.equal(booted.sent[0].kind, "start");
});

/** A lab's ask for the cine's paints rides the view worker's start; the product's start asks none. */
test("the cine's log is asked only by a lab, at start", () => {
  const started = (lab) => {
    const booted = View.boot();
    new View(booted, canvas, { meta: { frameCount: 3 }, decode: Infinity, size: {}, emit: () => {}, lab });
    return booted.sent[0].lab.logCine;
  };
  assert.equal(started(undefined), undefined);
  assert.equal(started({ logCine: true }), true);
});

/** A step wraps around the series, and the view worker is sent the wrapped index. */
test("a step wraps and is the view worker's show", () => {
  const { view, worker } = rig();
  view.show(-1);
  assert.equal(view.current, 2);
  view.show(4);
  assert.equal(view.current, 1);
  assert.deepEqual(worker.sent.filter((m) => m.kind === "show").map((m) => m.i), [2, 1]);
});

/**
 * The product's cine runs on the view worker's own timer, the next frame one period after the current one; while it
 * plays, the page's current frame is the one the view worker painted or withheld, and after the pause a step moves from
 * there.
 */
test("the cine is the view worker's, and the page follows what it paints", () => {
  const { view, worker, events } = rig();
  view.show(1);
  const before = performance.timeOrigin + performance.now();
  view.play(10);
  const play = worker.sent.at(-1);
  assert.equal(play.kind, "play");
  assert.equal(play.source, "timeout");
  assert.ok(Math.abs(play.t0 - (before - 100)) < 50, `frame 0 due a frame before the current one's: ${play.t0 - before} ms`);
  assert.equal(view.playing, true);
  worker.onmessage({ data: { kind: "event", type: "shown", i: 2 } });
  assert.equal(view.current, 2);
  assert.deepEqual(events.at(-1), ["shown", { kind: "event", type: "shown", i: 2 }]);
  worker.onmessage({ data: { kind: "event", type: "withheld", i: 0, reason: "refused" } });
  assert.equal(view.current, 0);
  worker.onmessage({ data: { kind: "event", type: "waiting", i: 1 } });
  assert.equal(view.current, 1);
  worker.onmessage({ data: { kind: "event", type: "shown", i: 2 } });
  view.pause();
  assert.equal(view.playing, false);
  worker.onmessage({ data: { kind: "event", type: "shown", i: 0 } });
  assert.equal(view.current, 2);
  view.show(view.current + 1);
  assert.equal(worker.sent.at(-1).i, 0);
});

/** A worker booted early whose script failed before the page had its metadata fails as not started. */
test("a booted view worker that did not load is said", () => {
  made.length = 0;
  const booted = View.boot();
  booted.onerror({ message: "" });
  const events = [];
  new View(booted, canvas, { meta: { frameCount: 3 }, decode: Infinity, size: {}, emit: (type, e) => events.push(`${type} ${e.scope}: ${e.reason}`) });
  assert.deepEqual(events, ["failed worker: the view worker did not start: its script did not load"]);
  assert.equal(booted.terminated, true);
});

let failed = 0;
for (const [name, fn] of tests) {
  try {
    await fn();
  } catch (e) {
    failed++;
    console.error(`FAIL ${name}: ${e.message}`);
  }
}
console.log(`view: ${tests.length - failed}/${tests.length} passed`);
process.exit(failed ? 1 : 0);
