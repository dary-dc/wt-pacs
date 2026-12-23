// node client/transport/consumer.test.mjs — what `connect` refuses before it starts the downloader; acks and unreadable deliveries; a delivered frame not failed.
import { readdirSync, readFileSync } from "node:fs";
import { DownloaderClient, LAB_KEYS, PRODUCT_KEYS } from "./consumer.js";

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};
const refusal = (opts) => DownloaderClient.connect("https://x.invalid/", "ab", { port: refused, ...opts }).then(() => "started", (e) => e.message);
/** A port whose first message fails: a start that reaches it gets as far as starting the downloader. */
const refused = { postMessage: (m) => { if (m.kind === "start") throw new Error("start posted"); }, terminate() {} };

globalThis.crossOriginIsolated = true;
// A group length must be a whole number of at least one frame.
for (const g of [0, 2.5, -1]) check(/groupLength/.test(await refusal({ groupLength: g })), `groupLength ${g} is refused`);
// Above one, the series' frame count is needed to cut its last group.
check(/frameCount/.test(await refusal({ groupLength: 4 })), "groupLength 4 without frameCount is refused");

// A key neither list names, a mistyped one or a function a structured clone would refuse, is refused by name.
for (const key of ["askdepth", "onPreview"]) check((await refusal({ [key]: 1 })) === `unknown option "${key}"`, `${key} is refused by name`);
// Every listed key, product's or lab's, reaches the start.
for (const key of Object.keys({ ...PRODUCT_KEYS, ...LAB_KEYS })) check((await refusal({ [key]: null })) === "start posted", `${key} is taken`);

/** The lists hold every key the downloader reads, and only those. */
function theListsAreTheKeysTheDownloaderReads() {
  const read = new Set([...readFileSync(new URL("./downloader.js", import.meta.url), "utf8").matchAll(/\bcfg\.(\w+)/g)].map((m) => m[1]));
  const listed = new Set(Object.keys({ ...PRODUCT_KEYS, ...LAB_KEYS }));
  check([...read].every((k) => listed.has(k)), `every key read is listed (unlisted: ${[...read].filter((k) => !listed.has(k))})`);
  check([...listed].every((k) => read.has(k)), `every key listed is read (never read: ${[...listed].filter((k) => !read.has(k))})`);
  check(Object.keys(PRODUCT_KEYS).every((k) => !(k in LAB_KEYS)), "no key in both lists");
}
theListsAreTheKeysTheDownloaderReads();

/** A product key is one the product's page or view sets; a key only a lab or a test sets is the lab's. */
function theProductKeysAreTheProductsOwn() {
  const view = new URL("../view/", import.meta.url);
  const files = readdirSync(view).filter((f) => f.endsWith(".js")).map((f) => new URL(f, view));
  const product = [...files, new URL("../viewer/viewer.js", import.meta.url)].map((u) => readFileSync(u, "utf8")).join("\n");
  const unset = Object.keys(PRODUCT_KEYS).filter((k) => !new RegExp(`\\b${k}\\b`).test(product));
  check(unset.length === 0, `every product key is named by the product (only a lab's or a test's: ${unset})`);
}
theProductKeysAreTheProductsOwn();

/** Nothing the product runs needs shared memory, so a page that is not cross-origin isolated starts, decoding or not: docs/client/evidence/isolation-need.md. */
async function aPageNotIsolatedStarts() {
  globalThis.crossOriginIsolated = false;
  for (const opts of [{}, { decode: false }]) {
    const got = await Promise.race([refusal(opts), new Promise((r) => setTimeout(() => r("no start in 1 s"), 1000))]);
    check(got === "start posted", `${JSON.stringify(opts)} starts on a page not isolated (${got})`);
  }
  globalThis.crossOriginIsolated = true;
}
await aPageNotIsolatedStarts();

/** The page acknowledges every frame it is handed, and reports an unreadable delivery with its decoder's id. */
async function acksAndUnreadable() {
  const sent = [];
  let worker;
  globalThis.Worker = class {
    constructor() {
      worker = this;
    }
    postMessage(m) {
      sent.push(m);
      if (m.kind === "dial") queueMicrotask(() => this.onmessage({ data: { kind: "started" } }));
    }
    terminate() {}
  };
  globalThis.crossOriginIsolated = true;
  const client = await DownloaderClient.connect("https://x.invalid/", "ab", { port: new Worker() });
  const port = {};
  worker.onmessage({ data: { kind: "pixel-port", port, decoder: 4 } });
  port.onmessage({ data: { index: 7, pixels: new Uint8Array(1) } });
  port.onmessageerror?.(new Event("messageerror"));
  const acks = sent.filter((m) => m.kind === "ack");
  check(acks.length === 1 && acks[0].index === 7, `one ack, for the frame (${JSON.stringify(acks)})`);
  check(sent.some((m) => m.kind === "undelivered" && m.decoder === 4), "an unreadable delivery is reported with its decoder");
  client.close();
}
await acksAndUnreadable();

/** A failure of a frame the page already has is dropped; once that frame is filled again, its failure is the page's. */
async function aDeliveredFrameIsNotFailed() {
  let worker;
  globalThis.Worker = class {
    constructor() {
      worker = this;
    }
    postMessage(m) {
      if (m.kind === "dial") queueMicrotask(() => this.onmessage({ data: { kind: "started" } }));
    }
    terminate() {}
  };
  globalThis.crossOriginIsolated = true;
  const failures = [];
  const client = await DownloaderClient.connect("https://x.invalid/", "ab", { port: new Worker(), onError: (f) => failures.push(f.frameIndex) });
  const port = {};
  worker.onmessage({ data: { kind: "pixel-port", port, decoder: 0 } });
  port.onmessage({ data: { index: 3, pixels: new Uint8Array(1) } });
  worker.onmessage({ data: { kind: "failed", index: 3, reason: "decoder 0 crashed (lost 2 times)" } });
  check(failures.length === 0, `a delivered frame's late failure is dropped (failed ${failures})`);
  client.want([3]);
  worker.onmessage({ data: { kind: "failed", index: 3, reason: "refused" } });
  check(failures.join() === "3", `filled again, its failure reaches onError (failed ${failures})`);
  client.close();
}
await aDeliveredFrameIsNotFailed();

/** A frame the downloader failed as lost says so, to a fill's onError and to an ask's rejection alike. */
async function aLostFrameSaysSo() {
  let worker;
  globalThis.Worker = class {
    constructor() {
      worker = this;
    }
    postMessage(m) {
      if (m.kind === "dial") queueMicrotask(() => this.onmessage({ data: { kind: "started" } }));
    }
    terminate() {}
  };
  globalThis.crossOriginIsolated = true;
  const failures = [];
  const client = await DownloaderClient.connect("https://x.invalid/", "ab", { port: new Worker(), onError: (f) => failures.push(f) });
  const reason = "the session was lost and could not be re-dialled";
  worker.onmessage({ data: { kind: "failed", index: 2, reason, lost: true } });
  worker.onmessage({ data: { kind: "failed", index: 4, reason: "refused" } });
  check(failures.map((f) => `${f.frameIndex}:${f.lost}`).join() === "2:true,4:false", `onError carries lost (${failures.map((f) => `${f.frameIndex}:${f.lost}`)})`);
  const asked = client.requestFrame(5).catch((e) => e);
  worker.onmessage({ data: { kind: "failed", index: 5, reason, lost: true } });
  const e = await asked;
  check(e?.lost === true, `an ask's rejection carries lost (${e?.lost})`);
  client.close();
}
await aLostFrameSaysSo();

/** A frame's bytes are a Uint8Array over its pixels, whether they came shared or transferred. */
async function bytesOverEitherBuffer() {
  let worker;
  globalThis.Worker = class {
    constructor() {
      worker = this;
    }
    postMessage(m) {
      if (m.kind === "dial") queueMicrotask(() => this.onmessage({ data: { kind: "started" } }));
    }
    terminate() {}
  };
  const got = [];
  const client = await DownloaderClient.connect("https://x.invalid/", "ab", { port: new Worker(), onFrame: (f) => got.push(f.bytes) });
  const port = {};
  worker.onmessage({ data: { kind: "pixel-port", port, decoder: 0 } });
  const buffers = [new SharedArrayBuffer(2), new ArrayBuffer(2)];
  buffers.forEach((pixels, index) => port.onmessage({ data: { index, pixels } }));
  check(got.length === 2 && got.every((b, k) => b instanceof Uint8Array && b.buffer === buffers[k]), `bytes over each buffer (${got.map((b) => b?.constructor.name)})`);
  client.close();
}
await bytesOverEitherBuffer();

/** `telemetry` is answered by the downloader's reply, in order, with the frames its cache took; a client that ends answers what is still waiting, and every later ask at once, with no link counters and no resume or recycle stamps. */
async function telemetryIsAnswered() {
  let worker;
  globalThis.Worker = class {
    constructor() {
      worker = this;
    }
    postMessage(m) {
      if (m.kind === "dial") queueMicrotask(() => this.onmessage({ data: { kind: "started" } }));
      if (m.kind === "telemetry" && !this.mute) queueMicrotask(() => this.onmessage({ data: { kind: "telemetry", link: { rttMs: 9 }, arrivals: { bytes: 5, frames: 1 } } }));
    }
    terminate() {}
  };
  globalThis.crossOriginIsolated = true;
  const client = await DownloaderClient.connect("https://x.invalid/", "ab", { port: new Worker() });
  worker.onmessage({ data: { kind: "cached", index: 3, ahead: true, waitingPeak: 0 } });
  const m = await client.telemetry();
  check(m.link?.rttMs === 9 && m.arrivals?.bytes === 5 && m.cached.ahead === 1 && m.cached.decoded === 0, `the downloader's answer and the frames cached (${JSON.stringify(m)})`);
  worker.mute = true;
  const waiting = client.telemetry();
  worker.onmessage({ data: { kind: "closed" } });
  const after = await Promise.race([waiting, new Promise((r) => setTimeout(() => r("still waiting"), 50))]);
  check(after?.link === null && after.arrivals === null && after.cached?.ahead === 1, `an ended client answers with no link counters (${JSON.stringify(after)})`);
  check(after?.resumedAt === null && after.recycledAt === null, `nor stamps, said as null (${JSON.stringify(after)})`);
  const late = await Promise.race([client.telemetry(), new Promise((r) => setTimeout(() => r("still waiting"), 50))]);
  check(late?.link === null, `an ask after the end is answered at once (${JSON.stringify(late)})`);
}
await telemetryIsAnswered();

/** `kept` follows the downloader's cache: what it held at the open, each frame it kept, not one it could not, and each it dropped. */
async function keptFollowsTheCache() {
  let worker;
  globalThis.Worker = class {
    constructor() {
      worker = this;
    }
    postMessage(m) {
      if (m.kind === "dial") queueMicrotask(() => this.onmessage({ data: { kind: "started" } }));
    }
    terminate() {}
  };
  globalThis.crossOriginIsolated = true;
  const client = await DownloaderClient.connect("https://x.invalid/", "ab", { port: new Worker() });
  worker.onmessage({ data: { kind: "kept", indices: [0, 1] } });
  worker.onmessage({ data: { kind: "cached", index: 5, ahead: true, kept: true, waitingPeak: 0 } });
  worker.onmessage({ data: { kind: "cached", index: 6, ahead: false, kept: false, waitingPeak: 0 } });
  worker.onmessage({ data: { kind: "uncached", index: 1 } });
  check([...client.kept].sort().join() === "0,5", `kept 0 and 5 (${[...client.kept]})`);
}
await keptFollowsTheCache();

/** The downloader's `closed` names no reason: a frame still waiting is refused with the consumer's own. */
async function closedIsTheConsumersReason() {
  let worker;
  globalThis.Worker = class {
    constructor() {
      worker = this;
    }
    postMessage(m) {
      if (m.kind === "dial") queueMicrotask(() => this.onmessage({ data: { kind: "started" } }));
    }
    terminate() {}
  };
  const client = await DownloaderClient.connect("https://x.invalid/", "ab", { port: new Worker() });
  const waiting = client.requestFrame(4).catch((e) => e.message);
  worker.onmessage({ data: { kind: "closed" } });
  const said = await waiting;
  check(said === "frame 4 unavailable: closed by the consumer", `a frame waiting at the close is refused with the consumer's reason (${said})`);
  check(client.stats().closed === "closed by the consumer", `and the client says it closed (${client.stats().closed})`);
}
await closedIsTheConsumersReason();

/** Joining a downloader the page started and dialled posts it nothing, and is ready at its `started`. */
async function aJoinPostsNothing() {
  const posted = [];
  const port = { postMessage: (m) => posted.push(m.kind), terminate() {} };
  const joining = DownloaderClient.join({ port });
  port.onmessage({ data: { kind: "started" } });
  const client = await joining;
  check(client instanceof DownloaderClient && posted.length === 0, `a join posts nothing to the downloader (${posted})`);
}
await aJoinPostsNothing();

console.log(failed ? `${failed} failed` : "consumer refusals, the configuration's keys, acks, unreadable deliveries, a delivered frame not failed, bytes over either buffer, telemetry answered, kept follows the cache, closed is the consumer's reason, a join posts nothing: ok");
process.exit(failed ? 1 : 0);
