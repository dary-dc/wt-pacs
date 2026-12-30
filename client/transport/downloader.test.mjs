// node client/transport/downloader.test.mjs — decoders a start makes, a timed-out ask, lost decodes; no browser.
import v8 from "node:v8";
import vm from "node:vm";
import { decodedCount, wantOrder } from "../view/controller.js";
globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
const posted = [];
// Every world posts here, its timers outliving its test: a test ends what its decoders owe (`answerAll`), or the 10 s decode deadline fails it here.
const leaked = (m) => m.kind === "failed" && /answered nothing in 10000 ms/.test(m.reason);
const record = (m) => (leaked(m) ? check(false, `a world left a decoder owing a frame: ${m.reason}`) : posted.push(m));
globalThis.postMessage = record;
/** The downloader's answer to `telemetry`, asked now. */
async function telemetryReply() {
  await onmessage({ data: { kind: "telemetry" } });
  return posted.findLast((m) => m.kind === "telemetry");
}
let made = 0;
globalThis.Worker = class {
  constructor() {
    made++;
  }
  postMessage() {}
};

/** A fresh downloader on a host reporting `cores`, started with no `decoders`: the workers it makes. */
async function decodersOn(cores) {
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: cores }, configurable: true });
  made = 0;
  await import(`./downloader.js?cores=${cores}`);
  onmessage({ data: { kind: "start", config: {} } });
  return made;
}

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};

// Two cores get two decoders: a third is no faster there and starves the page's main thread.
const two = await decodersOn(2);
check(two === 2, `2 cores: ${two} decoders, not 2`);
// Eight cores get three: the count is capped, not the core count.
const eight = await decodersOn(8);
check(eight === 3, `8 cores: ${eight} decoders, not 3`);
// A host that does not report its cores gets three.
const unknown = await decodersOn(undefined);
check(unknown === 3, `unreported cores: ${unknown} decoders, not 3`);

/** A transport's frame timeout is silence, as the stall's is: past a doubled wait, the ask is resumed, not failed. */
async function aTimedOutAskIsResumed() {
  let dials = 0;
  globalThis.fakeTransport = {
    connect: async () => {
      const dial = ++dials;
      return {
        requestFrame: (i) => dial === 1
          ? Promise.reject(Object.assign(new Error(`timeout waiting for frame ${i}: no byte for 15000 ms`), { name: "FrameTimeoutError" }))
          : Promise.resolve({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }),
        stats: () => ({ closed: null, lastByteAt: performance.now() }),
        fillFrames() {},
        endStream: async () => {},
        close() {},
      };
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport;`;
  posted.length = 0;
  await import("./downloader.js?timeout");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 1 } } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await onmessage({ data: { kind: "ask", index: 0 } });
  for (let n = 0; n < 50 && !posted.some((m) => m.kind === "frame"); n++) await new Promise((r) => setTimeout(r, 10));
  check(!posted.some((m) => m.kind === "failed"), `a timed-out ask is not failed (${posted.find((m) => m.kind === "failed")?.reason})`);
  check(dials === 2 && posted.some((m) => m.kind === "frame" && m.index === 0), `it is asked again on a new session (${dials} dials)`);
  const ends = posted.filter((m) => m.kind === "ended");
  check(JSON.stringify(ends) === '[{"kind":"ended","cause":"silent","code":null}]', `the page hears one silent end (${JSON.stringify(ends)})`);
  const { resumedAt } = await telemetryReply();
  check(resumedAt?.length === 1 && resumedAt[0] > performance.timeOrigin, `the telemetry reply stamps the resume, epoch ms (${resumedAt})`);
}
await aTimedOutAskIsResumed();

/** An ask whose stream a session's end cut short is owed to the re-dial, asked once on the next session and delivered once;
 *  the same cut on a session still live fails the frame. Mutants: the catch failing every cut; any rejection proving a loss. */
async function aCutAtTheSessionsEndIsAskedAgain() {
  for (const [name, closedAtCut] of [["cut-closed", true], ["cut-live", false]]) {
    let dials = 0;
    const asked = [];
    globalThis.fakeTransport = {
      connect: async () => {
        const dial = ++dials;
        let closed = null;
        return {
          requestFrame: (i) => {
            asked.push(`${dial}:${i}`);
            if (dial > 1) return Promise.resolve({ frameIndex: i, bytes: new Uint8Array(4), timing: {} });
            if (closedAtCut) closed = "session closed (code 1006)";
            return Promise.reject(new Error(`frame ${i} unavailable: truncated: 2 of 4 bytes`));
          },
          stats: () => ({ closed, lastByteAt: performance.now() }),
          fillFrames() {},
          endStream: async () => {},
          close() {},
        };
      },
    };
    const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
    posted.length = 0;
    await import(`./downloader.js?${name}`);
    await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 1 } } } });
    await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
    await onmessage({ data: { kind: "ask", index: 0 } });
    for (let n = 0; n < 50 && !posted.some((m) => m.kind === "frame" || m.kind === "failed"); n++) await new Promise((r) => setTimeout(r, 10));
    await new Promise((r) => setTimeout(r, 20));
    const frames = posted.filter((m) => m.kind === "frame" && m.index === 0).length;
    const failed = posted.filter((m) => m.kind === "failed" && m.index === 0);
    if (closedAtCut) check(failed.length === 0 && frames === 1 && asked.join() === "1:0,2:0", `a cut at the session's end: asked ${asked}, delivered ${frames}, failed ${failed.length}`);
    else check(failed.length === 1 && /truncated/.test(failed[0].reason) && frames === 0 && dials === 1, `a cut on a live session fails: asked ${asked}, failed ${failed.map((m) => m.reason)}`);
  }
}
await aCutAtTheSessionsEndIsAskedAgain();

/** Frames owed when the network goes quiet stay owed until a dial opens, however many fail first: an ask and a fill whose
 *  dials fail for 15 times `redialMs`, past the six tries, all arrive once, none failed. Mutant: the owed failed once the tries are spent. */
async function framesOwedThroughFailingDialsAllArrive() {
  const frame = (i) => ({ frameIndex: i, bytes: new Uint8Array(4), timing: {} });
  const fill = (from, to, onFrame) => { for (let i = from; i <= to; i++) onFrame(frame(i)); };
  let dials = 0;
  let darkUntil = Infinity;
  globalThis.fakeTransport = {
    connect: async (_url, _hash, options) => {
      const dial = ++dials;
      if (dial === 1) return { requestFrame: () => new Promise(() => {}), stats: () => ({ closed: null, lastByteAt: 0 }), fillFrames() {}, endStream: async () => {}, close() {} };
      if (performance.now() < darkUntil) throw new Error("Opening handshake failed");
      if (options.fill) setTimeout(() => fill(options.fill.from, options.fill.to, options.fill.onFrame));
      return { requestFrame: async (i) => frame(i), stats: () => ({ closed: null, lastByteAt: performance.now() }), fillFrames: fill, endStream: async () => {}, close() {} };
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // owed-through-failing-dials`;
  posted.length = 0;
  await import("./downloader.js?owed-through-failing-dials");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 20, redialMs: 10, tries: 6 } } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  darkUntil = performance.now() + 150;
  void onmessage({ data: { kind: "ask", index: 0 } });
  void onmessage({ data: { kind: "want", indices: [1, 2, 3] } });
  const arrived = () => new Set(posted.filter((m) => m.kind === "frame").map((m) => m.index));
  for (let n = 0; n < 100 && arrived().size < 4; n++) await new Promise((r) => setTimeout(r, 10));
  const failed = posted.filter((m) => m.kind === "failed");
  check(failed.length === 0, `no owed frame is failed while dials fail (${JSON.stringify(failed)})`);
  check([0, 1, 2, 3].every((i) => arrived().has(i)) && posted.filter((m) => m.kind === "frame").length === 4, `every owed frame arrives once, after ${dials} dials (${[...arrived()]})`);
  check(dials > 2 + 6, `the dials go on past the six tries (${dials} dials)`);
}
await framesOwedThroughFailingDialsAllArrive();

/** An ask and a want sent after the session closed re-dial; a dial that fails fails their frames as lost, not refused. */
async function aCommandsOwnRedialThatFailsIsLost() {
  for (const [label, command, indices] of [["ask", { kind: "ask", index: 4 }, [4]], ["want", { kind: "want", indices: [5, 6] }, [5, 6]]]) {
    let dials = 0;
    const closed = { at: null };
    globalThis.fakeTransport = {
      connect: async () => {
        if (++dials > 1) throw new Error("no route");
        return {
          requestFrame: () => new Promise(() => {}),
          stats: () => ({ closed: closed.at, lastByteAt: performance.now() }),
          fillFrames() {},
          endStream: async () => {},
          close() {},
        };
      },
    };
    const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // command-redial-${label}`;
    posted.length = 0;
    await import(`./downloader.js?command-redial-${label}`);
    await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 1, tries: 2 } } } });
    await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
    closed.at = { reason: "the peer went away" };
    await onmessage({ data: command });
    const fs = indices.map((i) => posted.find((m) => m.kind === "failed" && m.index === i));
    check(dials === 2, `${label}: a command after a closure re-dials (${dials} dials)`);
    const ends = posted.filter((m) => m.kind === "ended");
    check(JSON.stringify(ends) === '[{"kind":"ended","cause":"closed","code":null}]', `${label}: the page hears one close, with no code (${JSON.stringify(ends)})`);
    check(fs.every((f) => f?.lost === true), `${label}: its frames, failed by its own re-dial, are marked lost (${JSON.stringify(fs)})`);
  }
}
await aCommandsOwnRedialThatFailsIsLost();

/** Two asks that find the same session closed re-dial once between them, and the page hears that session's end once. */
async function aClosedSessionEndsOnce() {
  let dials = 0;
  const closed = { at: null };
  globalThis.fakeTransport = {
    connect: async () => {
      const dial = ++dials;
      await new Promise((r) => setTimeout(r, 5));
      return {
        requestFrame: (i) => Promise.resolve({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }),
        stats: () => ({ closed: dial === 1 ? closed.at : null, lastByteAt: performance.now() }),
        fillFrames() {},
        endStream: async () => {},
        close() {},
      };
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // closed-once`;
  posted.length = 0;
  await import("./downloader.js?closed-once");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 1 } } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  closed.at = "session closed (code 7): server stopping";
  await Promise.all([onmessage({ data: { kind: "ask", index: 1 } }), onmessage({ data: { kind: "ask", index: 2 } })]);
  const ends = posted.filter((m) => m.kind === "ended");
  check(JSON.stringify(ends) === '[{"kind":"ended","cause":"closed","code":7}]', `one end, its code and not its words (${JSON.stringify(ends)})`);
}
await aClosedSessionEndsOnce();

/**
 * A browser holds a dial back after failed ones, longer each time: a deadline that ends each dial unchanged never lets one
 * start, so a server back is never reached. The deadline doubles with each dial it ends, and is its own again once one opens.
 */
async function aDialHeldBackPastItsDeadlineIsWaitedOut() {
  const deadlines = [];
  let open = null;
  let hold = 0;
  globalThis.fakeTransport = {
    connect: (url, hash, { dialMs }) => {
      deadlines.push(dialMs);
      if (hold > dialMs) return new Promise((_, reject) => setTimeout(() => reject(Object.assign(new Error("held"), { name: "DialTimeoutError" })), dialMs));
      open = { closed: null };
      const s = open;
      return Promise.resolve({
        requestFrame: (i) => (s.closed ? Promise.reject(new Error("session closed")) : Promise.resolve({ frameIndex: i, bytes: new Uint8Array(4), timing: {} })),
        stats: () => ({ closed: s.closed, lastByteAt: 0 }),
        fillFrames() {},
        endStream: async () => {},
        close() { s.closed = "closed"; },
      });
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // held-back`;
  posted.length = 0;
  await import("./downloader.js?held-back");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 1, tries: 2, dialMs: 5 } } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  open.closed = "the server went";
  hold = 30;
  posted.length = 0;
  // The view's retry: each lost ask asked again, as a slice shown lossless is (client/view/controller.js).
  for (let n = 0; n < 12 && !posted.some((m) => m.kind === "frame"); n++) {
    await onmessage({ data: { kind: "ask", index: 3 } });
    for (let t = 0; t < 20 && !posted.some((m) => m.kind === "frame" || m.kind === "failed"); t++) await new Promise((r) => setTimeout(r, 5));
    posted.splice(0, posted.length, ...posted.filter((m) => m.kind !== "failed"));
  }
  check(posted.some((m) => m.kind === "frame" && m.index === 3), `a dial held back 30 ms past a 5 ms deadline is waited out (deadlines ${deadlines})`);
  open.closed = "the server went again";
  hold = 0;
  deadlines.length = 0;
  await onmessage({ data: { kind: "ask", index: 4 } });
  check(deadlines[0] === 5, `the deadline is its own again once a dial opens (${deadlines})`);
}
await aDialHeldBackPastItsDeadlineIsWaitedOut();

/** Only a dial the deadline ended lengthens the next one, up to 120 s: a refused dial leaves it as it was. */
async function onlyATimedOutDialLengthensTheNextUpToItsCap() {
  const deadlines = [];
  let error = "WebTransportError";
  globalThis.fakeTransport = {
    connect: (url, hash, { dialMs }) => {
      deadlines.push(dialMs);
      if (deadlines.length === 1) return Promise.resolve({ requestFrame: () => new Promise(() => {}), stats: () => ({ closed: "the server went", lastByteAt: 0 }), fillFrames() {}, endStream: async () => {}, close() {} });
      return Promise.reject(Object.assign(new Error("no dial"), { name: error }));
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // dial-cap`;
  await import("./downloader.js?dial-cap");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 1, tries: 2, dialMs: 5000 } } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  const ask = async (n) => {
    for (let k = 0; k < n; k++) await onmessage({ data: { kind: "ask", index: k } });
  };
  await ask(3);
  check(deadlines.slice(1).every((d) => d === 5000), `refused dials leave the deadline at 5000 ms (${deadlines})`);
  deadlines.length = 0;
  error = "DialTimeoutError";
  await ask(8);
  check([...new Set(deadlines)].join() === "5000,10000,20000,40000,80000,120000", `each timed-out dial doubles the next deadline (${deadlines})`);
  check(Math.max(...deadlines) === 120_000 && deadlines.at(-1) === 120_000, `the deadline stops at 120 000 ms (${deadlines})`);
}
await onlyATimedOutDialLengthensTheNextUpToItsCap();

/** Re-dials start `redialMs` apart: one the browser held past that (Chrome ends a silent handshake itself, after 4 s) is
 *  followed at once, and one refused at once waits out the rest. Mutants: the full wait after every failed dial; no wait. */
async function aRedialHeldPastTheWaitIsFollowedAtOnce() {
  const starts = [], ends = [];
  globalThis.fakeTransport = {
    connect: async () => {
      const n = starts.push(performance.now());
      if (n === 1) {
        const s = { closed: null };
        return { requestFrame: () => ((s.closed = "the path went"), Promise.reject(new Error("session closed"))), stats: () => ({ closed: s.closed, lastByteAt: 0 }), fillFrames() {}, endStream: async () => {}, close() {} };
      }
      if (n === 2) await new Promise((r) => setTimeout(r, 300));
      ends.push(performance.now());
      if (n < 4) throw new Error("no recent network activity");
      return { requestFrame: (i) => Promise.resolve({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }), stats: () => ({ closed: null, lastByteAt: performance.now() }), fillFrames() {}, endStream: async () => {}, close() {} };
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // held-past-wait`;
  posted.length = 0;
  await import("./downloader.js?held-past-wait");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 150, tries: 5 } } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await onmessage({ data: { kind: "ask", index: 0 } });
  for (let n = 0; n < 200 && !posted.some((m) => m.kind === "frame"); n++) await new Promise((r) => setTimeout(r, 5));
  const held = starts[2] - ends[0], refused = starts[3] - starts[2];
  check(starts.length === 4 && posted.some((m) => m.kind === "frame" && m.index === 0), `the ask is served on the fourth dial (${starts.length} dials)`);
  check(held < 50, `a dial held 300 ms, past the 150 ms wait, is followed at once (${held.toFixed(0)} ms later)`);
  check(refused >= 140, `a dial refused at once is followed 150 ms after its start (${refused.toFixed(0)} ms)`);
}
await aRedialHeldPastTheWaitIsFollowedAtOnce();


/** A transport whose fill and asks the test feeds by hand. */
function handFed() {
  const fed = { fill: null, asks: new Map() };
  globalThis.fakeTransport = {
    connect: async () => ({
      requestFrame: (i) => new Promise((resolve) => fed.asks.set(i, resolve)),
      stats: () => ({ closed: null, lastByteAt: performance.now() }),
      fillFrames: (from, to, onFrame) => (fed.fill = onFrame),
      endStream: async () => {},
      close() {},
    }),
  };
  return fed;
}

/** Decoder workers that come up at once and finish a frame only when the test says so. */
function handDecoders() {
  const made = [];
  globalThis.Worker = class {
    constructor() {
      this.decoding = [];
      made.push(this);
    }
    postMessage(m) {
      if (m.kind === "init") {
        this.init = m;
        this.toConsumer = m.toConsumer;
        queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
      }
      if (m.kind === "decode") this.decoding.push(m);
    }
    finish() {
      const m = this.decoding.shift();
      this.toConsumer.postMessage({ kind: "frame", index: m.index, pixels: new Uint8Array(1), stamps: m.stamps });
      this.onmessage({ data: { kind: "done", index: m.index } });
      return m;
    }
    fail() {
      const m = this.decoding.shift();
      this.onmessage({ data: { kind: "failed", index: m.index, reason: "undecodable: no frame" } });
      return m;
    }
    crash() {
      this.onerror({ message: "the stand-in crashed", preventDefault() {} });
    }
    terminate() {
      this.terminated = true;
    }
  };
  return made;
}

const settle = () => new Promise((r) => setTimeout(r, 0));

/** Ends a world's decodes: every frame its live decoders hold is finished, so no decode deadline outlives the test. */
async function answerAll(made) {
  for (let d; (d = made.find((x) => !x.terminated && x.decoding.length)); await settle()) d.finish();
}

const frame = (i) => ({ frameIndex: i, bytes: new Uint8Array(4), timing: {} });

/** The pool starts `decoders` decoders, never retires one, and dispatches asks first, at most `perDecoder` a decoder. */
async function theDecoderPool() {
  const fed = handFed();
  const made = handDecoders();
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // need`;
  await import("./downloader.js?need");
  await onmessage({ data: { kind: "start", config: { decoders: 3, perDecoder: 2, transport, decoderWorker: "x", survival: false } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  check(made.length === 3, `it starts ${made.length} decoders, not 3`);
  await onmessage({ data: { kind: "want", indices: [...Array(16).keys()] } });
  const busy = () => made.map((w) => w.decoding.length);
  for (let i = 0; i < 10; i++) fed.fill(frame(i));
  await settle();
  check(made.length === 3 && busy().every((n) => n === 2), `a queue fills the pool, perDecoder each (${busy()})`);
  const ask = onmessage({ data: { kind: "ask", index: 11 } });
  await settle();
  fed.asks.get(11)(frame(11));
  await ask;
  await settle();
  made[0].finish();
  check(made[0].decoding.at(-1)?.index === 11, `a freed decoder takes the ask before queued fill frames (${made[0].decoding.map((m) => m.index)})`);
  while (made.some((w) => w.decoding.length)) {
    for (const w of made) if (w.decoding.length) w.finish();
    await settle();
  }
  for (const i of [10, 12, 13]) fed.fill(frame(i));
  await settle();
  check(made.length === 3 && busy().every((n) => n === 1), `idle decoders stay in the pool: three frames on three (${busy()})`);
  for (const w of made) w.finish();
}
await theDecoderPool();

/** The lab's `pixels` reaches every decoder the downloader starts. */
async function pixelsReachTheDecoders() {
  handFed();
  const made = handDecoders();
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // pixels`;
  await import("./downloader.js?pixels");
  await onmessage({ data: { kind: "start", config: { decoders: 2, transport, decoderWorker: "x", survival: false, pixels: "transfer" } } });
  check(made.length === 2 && made.every((w) => w.init.pixels === "transfer"), `pixels reaches ${made.filter((w) => w.init.pixels === "transfer").length} of ${made.length} decoders`);
}
await pixelsReachTheDecoders();

/** A downloader on hand-fed transport and decoders, filling frames 0–3, one decoder taking two frames at a time. */
async function lossWorld(name, survival = false, more = {}) {
  const fed = handFed();
  const made = handDecoders();
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
  await import(`./downloader.js?${name}`);
  await onmessage({ data: { kind: "start", config: { decoders: 1, perDecoder: 2, transport, decoderWorker: "x", survival, ...more } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  posted.length = 0;
  return { fed, made, failed: () => posted.filter((m) => m.kind === "failed") };
}

/** A decoder that crashes is terminated and replaced, and the frames it held are asked again and decoded by the new one. */
async function aCrashIsRecovered() {
  const { fed, made, failed } = await lossWorld("crash");
  fed.fill(frame(0));
  fed.fill(frame(1));
  await settle();
  made[0].crash();
  await settle();
  check(made[0].terminated && made.length === 2, `the crashed decoder is terminated and a new one made (${made.length} made)`);
  check(fed.asks.has(0) && fed.asks.has(1), `both frames it held are asked again (${[...fed.asks.keys()]})`);
  fed.asks.get(0)?.(frame(0));
  fed.asks.get(1)?.(frame(1));
  await settle();
  check(made[1]?.decoding.map((m) => m.index).join() === "0,1", `the new decoder takes them (${made[1].decoding.map((m) => m.index)})`);
  check(failed().length === 0, `nothing fails (${failed().map((m) => m.reason)})`);
  made[1].finish();
  made[1].finish();
}
await aCrashIsRecovered();

/** A decoded frame the page has not acknowledged is asked again when the page reports an unreadable delivery; one it acknowledged is not. */
async function anUnreadDeliveryIsRecovered() {
  const { fed, made } = await lossWorld("undelivered");
  fed.fill(frame(0));
  fed.fill(frame(1));
  await settle();
  const first = made[0].finish();
  const second = made[0].finish();
  await onmessage({ data: { kind: "ack", index: first.index } });
  await onmessage({ data: { kind: "undelivered", decoder: 0 } });
  await settle();
  check(made[0].terminated && made.length === 2, `the decoder is replaced (${made.length} made)`);
  check(fed.asks.has(second.index) && !fed.asks.has(first.index), `only the unacknowledged frame is asked again (${[...fed.asks.keys()]})`);
}
await anUnreadDeliveryIsRecovered();

/** A decode that never answers is cut off at `decodeMs`: the decoder is replaced and both frames it held are asked again. */
async function aHangIsRecovered() {
  const { fed, made } = await lossWorld("hang", { decodeMs: 30, stallMs: 60_000 });
  fed.fill(frame(0));
  fed.fill(frame(1));
  await settle();
  await new Promise((r) => setTimeout(r, 60));
  check(made[0].terminated && made.length === 2, `the hung decoder is replaced (${made.length} made)`);
  check(fed.asks.has(0) && fed.asks.has(1), `both frames it held are asked again (${[...fed.asks.keys()]})`);
}
await aHangIsRecovered();

/**
 * A deadline that fires late found the downloader's own thread stopped, as a hidden or frozen page stops it: the
 * decoder had no time either, so it is given its deadline again, not replaced, and its group stays whole; a decoder
 * still silent through a deadline of running time is replaced. docs/reviews/hidden-page-decode.md
 */
async function aFrozenPageKeepsItsDecoder() {
  const freeze = async (name, survival = { decodeMs: 100, frozenMs: 50, stallMs: 60_000 }, ms = 400) => {
    const world = await lossWorld(name, survival);
    world.fed.fill(frame(0));
    await settle();
    const until = performance.now() + ms;
    while (performance.now() < until);
    await settle();
    return world;
  };
  const { fed, made, failed } = await freeze("frozen");
  check(!made[0].terminated && made.length === 1, `a decoder the page's freeze held up is kept (${made.length} made)`);
  made[0].finish();
  fed.fill(frame(1));
  await settle();
  check(made[0].decoding.map((m) => m.index).join() === "1", `and takes the next frame of its group (${made[0].decoding.map((m) => m.index)})`);
  check(failed().length === 0, `nothing fails (${failed().map((m) => `${m.index}: ${m.reason}`)})`);
  made[0].finish();
  const silent = await freeze("frozen-silent");
  await new Promise((r) => setTimeout(r, 250));
  check(silent.made[0].terminated && silent.made.length === 2, `a decoder silent a deadline past the freeze, the page running, is replaced (${silent.made.length} made)`);
  silent.fed.asks.get(0)?.(frame(0));
  await settle();
  silent.made[1]?.finish();
  const byDefault = await freeze("frozen-default", { decodeMs: 100, stallMs: 60_000 }, 1300);
  check(!byDefault.made[0].terminated, "the default freeze bound keeps a decoder held up 1.2 s past its deadline");
  byDefault.made[0].finish();
}
await aFrozenPageKeepsItsDecoder();

/** A frame lost twice fails by name, through `failed`, and is not asked a third time. */
async function lostTwiceFailsLoudly() {
  const { fed, made, failed } = await lossWorld("twice");
  fed.fill(frame(0));
  await settle();
  made[0].crash();
  await settle();
  fed.asks.get(0)(frame(0));
  await settle();
  const asked = fed.asks.size;
  made[1].crash();
  await settle();
  check(failed().some((m) => m.index === 0 && /crashed/.test(m.reason)), `frame 0 fails by name (${failed().map((m) => `${m.index}: ${m.reason}`)})`);
  check(fed.asks.size === asked, `and is not asked again (${fed.asks.size} asks, not ${asked})`);
}
await lostTwiceFailsLoudly();

const inGroups = { groupLength: 4, frameCount: 8 };
const indicesOf = (d) => d.decoding.map((m) => m.index).join();

/** A decoder lost mid-group, its keyframe already acknowledged: the new decoder is given the group from its keyframe, and the frame it held arrives. */
async function aGroupLostWithItsDecoderIsDecodedAgain() {
  const { fed, made, failed } = await lossWorld("group-crash", false, inGroups);
  fed.fill(frame(0));
  fed.fill(frame(1));
  await settle();
  made[0].finish();
  await onmessage({ data: { kind: "ack", index: 0 } });
  made[0].crash();
  await settle();
  check(fed.asks.has(0) && fed.asks.has(1), `the keyframe is asked again with the frame the lost decoder held (${[...fed.asks.keys()]})`);
  fed.asks.get(0)?.(frame(0));
  fed.asks.get(1)?.(frame(1));
  await settle();
  check(indicesOf(made[1]) === "0,1", `the new decoder takes the group from its keyframe (${indicesOf(made[1])})`);
  check(failed().length === 0, `frame 1 is not withheld (${failed().map((m) => `${m.index}: ${m.reason}`)})`);
  await answerAll(made);
}
await aGroupLostWithItsDecoderIsDecodedAgain();

/** A frame the page acknowledges only after its decoder was lost is still decoded again when a later frame of its group needs it. */
async function aLateAckKeepsTheGroupsReference() {
  const { fed, made, failed } = await lossWorld("group-late-ack", false, inGroups);
  for (const i of [0, 1, 2]) fed.fill(frame(i));
  await settle();
  made[0].finish();
  await onmessage({ data: { kind: "ack", index: 0 } });
  made[0].finish();
  await settle();
  made[0].crash();
  await settle();
  await onmessage({ data: { kind: "ack", index: 1 } });
  for (const i of [0, 1, 2]) fed.asks.get(i)?.(frame(i));
  await settle();
  for (let k = 0; k < 2 && made[1]?.decoding.length; k++) made[1].finish();
  await settle();
  check(made[1]?.decoding.map((m) => m.index).join() === "2", `frame 2 reaches the new decoder after 0 and 1 (${made[1]?.decoding.map((m) => m.index)})`);
  check(failed().length === 0, `nothing is withheld (${failed().map((m) => `${m.index}: ${m.reason}`)})`);
  await answerAll(made);
}
await aLateAckKeepsTheGroupsReference();

/**
 * A decode failing mid-group, as one the stall bound flushed: the group is decoded again from its keyframe on a new
 * decoder, once, so its later frames arrive; failing again, it and the rest of its group fail by name and nothing is asked a third time.
 */
async function aGroupBrokenMidwayIsDecodedAgainOnce() {
  const broken = async (name) => {
    const world = await lossWorld(name, false, inGroups);
    for (const i of [0, 1, 2, 3]) world.fed.fill(frame(i));
    await settle();
    for (const i of [0, 1]) {
      world.made[0].finish();
      await onmessage({ data: { kind: "ack", index: i } });
    }
    await settle();
    world.made[0].fail();
    await settle();
    for (const i of [0, 1, 2, 3]) world.fed.asks.get(i)?.(frame(i));
    await settle();
    return world;
  };
  const { fed, made, failed } = await broken("group-broken");
  check(made[0].terminated && made.length === 2, `the decoder whose group broke is replaced (${made.length} made)`);
  check([0, 1, 2, 3].every((i) => fed.asks.has(i)), `the group is asked again from its keyframe (${[...fed.asks.keys()]})`);
  const took = [];
  for (let k = 0; k < 4 && made[1]?.decoding.length; k++) took.push(made[1].finish().index);
  await settle();
  for (let k = 0; k < 4 && made[1]?.decoding.length; k++) took.push(made[1].finish().index);
  check(took.join() === "0,1,2,3", `the new decoder decodes it through, its later frames with it (${took})`);
  check(failed().length === 0, `nothing is withheld (${failed().map((m) => `${m.index}: ${m.reason}`)})`);

  const again = await broken("group-broken-twice");
  for (const i of [0, 1]) again.made[1].finish();
  await settle();
  again.fed.asks.clear();
  again.made[1].fail();
  await settle();
  again.made[1].fail();
  await settle();
  const names = again.failed().map((m) => m.index).join();
  check(again.made.length === 2 && again.fed.asks.size === 0, `failing again, the group is not asked a third time (${again.made.length} made, asks ${[...again.fed.asks.keys()]})`);
  check(names === "2,3", `and its failed frame and the rest of its group fail by name (${names})`);
}
await aGroupBrokenMidwayIsDecodedAgainOnce();

/** A decoder lost holding only its group's keyframe re-asks nothing before it, so a later mid-group failure there is still decoded again from the keyframe. */
async function aLostKeyframeSpendsNoReask() {
  const { fed, made, failed } = await lossWorld("group-key-lost", false, inGroups);
  fed.fill(frame(0));
  await settle();
  made[0].crash();
  await settle();
  fed.asks.get(0)?.(frame(0));
  for (const i of [1, 2, 3]) fed.fill(frame(i));
  await settle();
  for (const i of [0, 1]) {
    made[1].finish();
    await onmessage({ data: { kind: "ack", index: i } });
    await settle();
  }
  fed.asks.clear();
  made[1].fail();
  await settle();
  check(made.length === 3, `the decoder whose group broke is replaced (${made.length} made)`);
  check([0, 1, 2].every((i) => fed.asks.has(i)), `the group is asked again from its keyframe (${[...fed.asks.keys()]})`);
  check(failed().length === 0, `frame 2 is not failed (${failed().map((m) => `${m.index}: ${m.reason}`)})`);
}
await aLostKeyframeSpendsNoReask();

/** A frame acknowledged late after its decoder was lost is decoded again only when the next frame of its own group waits on it. */
async function aLateAckNothingWaitsOnIsNotDecodedAgain() {
  const lateAck = async (name, frameCount, late) => {
    const { fed, made } = await lossWorld(name, false, { groupLength: 4, frameCount });
    await onmessage({ data: { kind: "want", indices: [...Array(frameCount).keys()] } });
    for (let i = 0; i <= late + 1 && i < frameCount; i++) fed.fill(frame(i));
    for (let i = 0; i < late; i++) {
      await settle();
      made[0].finish();
      await onmessage({ data: { kind: "ack", index: i } });
    }
    await settle();
    made[0].finish();
    await settle();
    made[0].crash();
    await settle();
    await onmessage({ data: { kind: "ack", index: late } });
    for (const [i, answer] of fed.asks) answer(frame(i));
    await settle();
    const took = [];
    for (let k = 0; k < 8 && made[1]?.decoding.length; k++) took.push(made[1].finish().index), await settle();
    return took;
  };
  const seriesEnd = await lateAck("late-ack-series-end", 6, 5);
  check(!seriesEnd.includes(5), `the series' last frame is not decoded again (${seriesEnd})`);
  const groupEnd = await lateAck("late-ack-group-end", 8, 3);
  check(!groupEnd.includes(3), `nor a group's last frame, the next group's keyframe in hand (${groupEnd})`);
}
await aLateAckNothingWaitsOnIsNotDecodedAgain();

/**
 * A frame the page has is never failed: handed to the page, its decoder lost before the page's ack is back and the
 * next decoder lost too, it reaches `onFrame` alone, and the frame those decoders were lost on fails by name.
 */
async function aDeliveredFrameIsNotFailed() {
  const fed = handFed();
  const decoders = handDecoders();
  const Decoder = globalThis.Worker;
  const acks = [];
  let page;
  globalThis.Worker = class {
    constructor(url) {
      if (url !== "downloader") return new Decoder();
      page = this;
    }
    postMessage(m) {
      if (m.kind === "ack") acks.push(m);
      else onmessage({ data: m });
    }
    terminate() {}
  };
  globalThis.MessageChannel = class {
    port1 = { postMessage: (m) => this.port2.onmessage({ data: m }) };
    port2 = {};
  };
  globalThis.postMessage = (m) => page.onmessage({ data: m });
  globalThis.crossOriginIsolated = true;
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // delivered`;
  await import("./downloader.js?delivered");
  const { DownloaderClient } = await import("./consumer.js");
  const got = [];
  const failures = [];
  const c = await DownloaderClient.connect("https://x.invalid/", "ab", {
    port: new Worker("downloader"), decoders: 1, perDecoder: 2, askDepth: 1, transport, decoderWorker: "x", survival: false,
    onFrame: (f) => got.push(f.frameIndex), onError: (f) => failures.push(f),
  });
  c.want([0, 1]);
  await settle();
  fed.fill(frame(0));
  fed.fill(frame(1));
  await settle();
  decoders[0].finish();
  decoders[0].crash();
  await settle();
  fed.asks.get(0)?.(frame(0));
  fed.asks.get(1)?.(frame(1));
  await settle();
  decoders[1].crash();
  await settle();
  for (const m of acks.splice(0)) await onmessage({ data: m });
  const failed = failures.map((f) => `${f.frameIndex}: ${f.reason}`);
  check(got.join() === "0" && failures.length === 1 && failures[0].frameIndex === 1 && /crashed/.test(failures[0].reason),
    `frame 0 is delivered and not failed, frame 1 fails by name (delivered ${got}; failed ${failed})`);
  c.close();
  globalThis.postMessage = record;
}
await aDeliveredFrameIsNotFailed();

/** After an ask during a fill, the remainder is re-issued exactly once, on the asked frame's head: not before it, not again when the ask lands. */
async function theRemainderIsReissuedOnce() {
  {
    const expected = ["", "3-6", "3-6"];
    const fills = [];
    const asks = new Map();
    let onFrame;
    globalThis.fakeTransport = {
      connect: async () => ({
        requestFrame: (i, onHead) => new Promise((resolve) => asks.set(i, { resolve, onHead })),
        stats: () => ({ closed: null, lastByteAt: performance.now() }),
        fillFrames: (from, to, f) => {
          fills.push(`${from}-${to}`);
          onFrame = f;
        },
        endStream: async () => {},
        close() {},
      }),
    };
    const transport = "data:text/javascript,export const TransportSession = globalThis.fakeTransport; // refill";
    await import("./downloader.js?refill");
    const config = { decode: false, decoders: 0, transport, survival: false };
    await onmessage({ data: { kind: "start", config } });
    await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
    await onmessage({ data: { kind: "want", indices: [...Array(8).keys()] } });
    for (const i of [0, 1, 2]) onFrame(frame(i));
    await onmessage({ data: { kind: "ask", index: 7 } });
    await settle();
    const seen = [fills.slice(1).join()];
    asks.get(7).onHead?.();
    seen.push(fills.slice(1).join());
    asks.get(7).resolve(frame(7));
    await settle();
    seen.push(fills.slice(1).join());
    check(seen.join("|") === expected.join("|"), `remainders after the ask, its head, its landing: ${seen.join(" | ")}, not ${expected.join(" | ")}`);
  }
}
await theRemainderIsReissuedOnce();

/**
 * The downloader keeps each decoder's end of its pixel channel reachable for the decoder's life: Firefox deletes
 * the frames in flight through a transferred port once the sender's object is collected.
 */
async function portsOutliveCollection() {
  v8.setFlagsFromString("--expose-gc");
  const gc = vm.runInNewContext("gc");
  // Plain objects stand in for the ports: Node keeps its own entangled ports alive whatever the downloader holds.
  globalThis.MessageChannel = class {
    port1 = {};
    port2 = {};
  };
  const ports = [];
  globalThis.Worker = class {
    postMessage(m) {
      if (m.kind !== "init") return;
      ports.push(new WeakRef(m.toConsumer));
      queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
    }
  };
  await import("./downloader.js?ports");
  await onmessage({ data: { kind: "start", config: { decoders: 3, decoderWorker: "x", survival: false } } });
  posted.length = 0;
  for (let i = 0; i < 5; i++) {
    await settle();
    gc();
  }
  const alive = ports.filter((p) => p.deref() !== undefined).length;
  check(ports.length === 3 && alive === 3, `${alive} of ${ports.length} decoders' ports survive a collection, not 3 of 3`);
}
await portsOutliveCollection();

/** A transport that serves asks in the order they were sent, as the server does, when the test says so; fills are only recorded. */
function servedInOrder() {
  const w = { fills: [], asks: [], owed: [], onFill: null };
  globalThis.fakeTransport = {
    connect: async () => ({
      requestFrame: (i) => new Promise((resolve) => (w.asks.push(i), w.owed.push(() => resolve(frame(i))))),
      stats: () => ({ closed: null, lastByteAt: performance.now() }),
      fillFrames: (from, to, onFrame, onError) => (w.fills.push([from, to]), (w.onFill = onFrame), (w.onFillError = onError)),
      endStream: async () => {},
      // As the ring does: the next frame read into a buffer handed back overwrites it.
      releaseWireBuffer: (buffer) => new Uint8Array(buffer).fill(0),
      close() {},
    }),
  };
  w.serveOne = async () => (w.owed.shift()(), await settle());
  return w;
}

async function wantWorld(name, config) {
  const w = servedInOrder();
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
  await import(`./downloader.js?${name}`);
  await onmessage({ data: { kind: "start", config: { transport, survival: false, ...config } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  posted.length = 0;
  return w;
}

/** A want nearest-first from frame 40: its first D_min misses go out as asks in its order, topped up as each lands, and arrive in its order. */
async function aWantArrivesInItsOrder() {
  const w = await wantWorld("want-order", { decode: false, decoders: 0 });
  const want = [40];
  for (let d = 1; want.length < 76; d++) for (const i of [40 + d, 40 - d]) if (i >= 0 && i < 76) want.push(i);
  await onmessage({ data: { kind: "want", indices: want } });
  check(w.asks.join() === want.slice(0, 4).join() && w.fills.length === 0, `the first asks are the want's first 4 (${w.asks}, runs ${JSON.stringify(w.fills)})`);
  let deepest = 0;
  while (w.owed.length) {
    deepest = Math.max(deepest, w.owed.length);
    await w.serveOne();
  }
  const order = posted.filter((m) => m.kind === "frame").map((m) => m.index);
  check(order.join() === want.join(), `frames arrive in the want's order (${order.slice(0, 8)} …)`);
  check(deepest === 4, `at most D_min asks owed at once, and D_min reached (${deepest})`);
  w.asks.length = 0;
  await onmessage({ data: { kind: "want", indices: [10, 11, 12, 13, 14, 15] } });
  check(JSON.stringify(w.fills) === "[[10,15]]" && w.asks.length === 0, `an ascending want is one run (${JSON.stringify(w.fills)}, asks ${w.asks})`);
  w.onFill(frame(10));
  await onmessage({ data: { kind: "want", indices: [30, 31, 32] } });
  check(w.fills.length === 1, `a want ascending fewer than D_min frames, or behind a run, is no new run (${JSON.stringify(w.fills)})`);
}
await aWantArrivesInItsOrder();

/** A world whose session records each list the page sends, as its order; `quiet`, each session's last byte at its opening. */
async function listWorld(name, config, quiet = false) {
  const w = servedInOrder();
  const connect = globalThis.fakeTransport.connect;
  w.lists = [];
  w.dials = 0;
  globalThis.fakeTransport.connect = async () => {
    const s = Object.assign(await connect(), { want: (order, onFrame) => (w.lists.push(order), (w.onWant = onFrame)) });
    const openedAt = performance.now();
    w.dials += 1;
    return quiet ? Object.assign(s, { stats: () => ({ closed: null, lastByteAt: openedAt }) }) : s;
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
  await import(`./downloader.js?${name}`);
  await onmessage({ data: { kind: "start", config: { transport, survival: false, decode: false, decoders: 0, ...config } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  posted.length = 0;
  return w;
}

/**
 * Under `list`, the want's frames not held go as one `want` of ranges in its order, at each change of the want, never for
 * a landing, and no ask goes; a frame landed in this connection and wanted back is asked by name once and no list names
 * it. Without `list`, today's asks and no list. Mutants: the same-want check removed (a second list after the landing);
 * no ask by name (the frame listed); the ask's frame left in the list; `listed` true without `list` (no asks).
 */
async function aListGoesInPlaceOfAsks() {
  const w = await listWorld("list-sent", { list: true });
  await onmessage({ data: { kind: "want", indices: [40, 41, 39, 42, 38, 30] } });
  check(JSON.stringify(w.lists) === "[[[40,41],[39,39],[42,42],[38,38],[30,30]]]" && w.asks.length === 0, `one list of ranges, no ask (${JSON.stringify(w.lists)}, asks ${w.asks})`);
  w.onWant(frame(40));
  await settle();
  await onmessage({ data: { kind: "want", indices: [41, 39, 42, 38, 30] } });
  check(w.lists.length === 1, `a landing sends no list (${JSON.stringify(w.lists)})`);
  await onmessage({ data: { kind: "want", indices: [12, 11, 10, 9] } });
  check(JSON.stringify(w.lists.at(-1)) === "[[12,9]]", `a new want is a new list, its run descending (${JSON.stringify(w.lists.at(-1))})`);
  const sent = w.lists.length;
  await onmessage({ data: { kind: "want", indices: [40, 12, 11, 10, 9] } });
  await onmessage({ data: { kind: "want", indices: [40, 11, 12, 10, 9] } });
  const later = JSON.stringify(w.lists.slice(sent));
  check(w.asks.join() === "40" && later === "[[[11,12],[10,9]]]", `a landed frame wanted back is asked by name once and listed never (asks ${w.asks}, lists ${later})`);
  const off = await listWorld("list-off", {});
  await onmessage({ data: { kind: "want", indices: [40, 41, 39, 42] } });
  check(off.lists.length === 0 && off.asks.join() === "40,41,39,42", `without list, today's asks (${off.asks}, lists ${JSON.stringify(off.lists)})`);
  while (off.owed.length) await off.serveOne();
}
await aListGoesInPlaceOfAsks();

/**
 * A new connection is sent the whole list once adopted, and a frame landed on the old one and wanted back is listed,
 * not asked by name: its server has written nothing. Mutants: `adopt`'s list removed (the re-dial sends only its
 * opening run); the frames landed kept across connections (40 asked by name, not listed).
 */
async function aNewConnectionIsSentTheWholeList() {
  const w = await listWorld("list-redial", { list: true, survival: { stallMs: 20, redialMs: 1 } }, true);
  await onmessage({ data: { kind: "want", indices: [40, 41, 42] } });
  w.onWant(frame(40));
  await settle();
  for (let n = 0; n < 50 && w.dials < 2; n++) await new Promise((r) => setTimeout(r, 10));
  await settle();
  check(w.dials === 2 && JSON.stringify(w.lists.slice(1)) === "[[[41,42]]]", `a re-dial is sent the whole list (${w.dials} dials, lists ${JSON.stringify(w.lists)})`);
  await onmessage({ data: { kind: "want", indices: [40, 41, 42] } });
  check(JSON.stringify(w.lists.slice(2)) === "[[[40,42]]]" && w.asks.length === 0, `a frame landed on the old connection is listed on the new, not asked by name (lists ${JSON.stringify(w.lists)}, asks ${w.asks})`);
  for (const i of [40, 41, 42]) w.onWant(frame(i));
  await settle();
}
await aNewConnectionIsSentTheWholeList();

/** A frame a newer list drops is no longer owed: once the newer list has landed, the silence watch has nothing to wait
 *  for and no re-dial comes. Mutant: a frame dropped from the list kept in `wanted` (a re-dial for it). */
async function aFrameDroppedFromTheListIsNotOwed() {
  const w = await listWorld("list-dropped", { list: true, survival: { stallMs: 20, redialMs: 1 } }, true);
  await onmessage({ data: { kind: "want", indices: [40, 41] } });
  await onmessage({ data: { kind: "want", indices: [10] } });
  w.onWant(frame(10));
  await new Promise((r) => setTimeout(r, 100));
  check(w.dials === 1 && posted.every((m) => m.kind !== "ended"), `a frame dropped from the list is not waited for (${w.dials} dials)`);
}
await aFrameDroppedFromTheListIsNotOwed();

/** A visit with a keep part keeps today's asks under `list`, and sends no list. Mutant: `listed` true beside a keep part. */
async function aKeepPartKeepsTodaysAsks() {
  const w = await listWorld("list-keep", { list: true, keepMs: 10_000 });
  await onmessage({ data: { kind: "want", indices: [40, 41, 39, 42] } });
  check(w.lists.length === 0 && w.asks.join() === "40,41,39,42", `beside a keep part, today's asks (${w.asks}, lists ${JSON.stringify(w.lists)})`);
  while (w.owed.length) await w.serveOne();
}
await aKeepPartKeepsTodaysAsks();

/**
 * A want replaced while its run is decoding and in flight: no index is dispatched to a decoder twice, no frame the run
 * delivered is asked again, and nothing fails.
 */
async function aReplacedWantKeepsWhatIsOwed() {
  const dispatched = new Map();
  const decoders = [];
  globalThis.Worker = class {
    constructor() {
      this.decoding = [];
      decoders.push(this);
    }
    postMessage(m) {
      if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
      if (m.kind === "decode") {
        this.decoding.push(m);
        dispatched.set(m.index, (dispatched.get(m.index) ?? 0) + 1);
      }
    }
    terminate() {}
  };
  const w = await wantWorld("want-replaced", { decoders: 2, perDecoder: 2, decoderWorker: "x" });
  const ten = [...Array(10).keys()];
  await onmessage({ data: { kind: "want", indices: ten } });
  for (const i of [0, 1, 2, 3]) w.onFill(frame(i));
  await settle();
  // The view moves to frame 7 and wants 10 next: 0–3 are decoding, 4 and 5 already in flight.
  await onmessage({ data: { kind: "want", indices: [7, 10, 6, 8, 5, 9, 4, 3, 2, 1, 0] } });
  check(w.asks.join() === "7,10", `the head and what the old run did not hold are asked, while that run may still be in flight (${w.asks})`);
  w.onFill(frame(4));
  w.onFill(frame(5));
  await settle();
  await w.serveOne();
  check(w.asks.join() === "7,10,6,8,9", `once the head lands, the run's unsent frames are asked in the want's order (${w.asks})`);
  while (w.owed.length) await w.serveOne();
  await onmessage({ data: { kind: "want", indices: [3, 2, 1, 0] } });
  for (let busy = true; busy; ) {
    busy = false;
    for (const d of decoders) {
      const m = d.decoding.shift();
      if (!m) continue;
      busy = true;
      d.onmessage({ data: { kind: "done", index: m.index } });
      await onmessage({ data: { kind: "ack", index: m.index } });
    }
    await settle();
  }
  const once = [...ten, 10].every((i) => dispatched.get(i) === 1);
  check(once, `each index dispatched once (${JSON.stringify(Object.fromEntries(dispatched))})`);
  check(JSON.stringify(w.fills) === "[[0,9]]" && w.asks.every((i) => i > 5), `the run once, and no frame it delivered asked again (runs ${JSON.stringify(w.fills)}, asks ${w.asks})`);
  check(!posted.some((m) => m.kind === "failed"), `nothing failed (${posted.map((m) => m.kind)})`);
}
await aReplacedWantKeepsWhatIsOwed();

/**
 * An exact frame, entry `from + i`, is asked of the session beside the fill, which goes on unended
 * and is not asked again; it decodes on its own decoder, started by the `exact` message with the exact digests at entries
 * `from..`, never on the view's. Mutants: the exact ask taken as a view ask; the digests not offset.
 */
async function anExactEntryIsAskedBesideTheFill() {
  const w = servedInOrder();
  const made = handDecoders();
  w.ends = [];
  const connect = globalThis.fakeTransport.connect;
  globalThis.fakeTransport.connect = async () => ({ ...(await connect()), endStream: async () => w.ends.push("end") });
  const transport = "data:text/javascript,export const TransportSession = globalThis.fakeTransport; // one-downloader";
  await import("./downloader.js?one-downloader");
  await onmessage({ data: { kind: "start", config: { transport, survival: false, decoders: 1 } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await onmessage({ data: { kind: "want", indices: [...Array(10).keys()] } });
  const digests = [...Array(10).keys()].map((i) => String(i).padStart(16, "0"));
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests } });
  await settle();
  const [view, exact] = made;
  check(made.length === 2 && exact.init.digests.length === 20 && exact.init.digests[13] === digests[3] && exact.init.digests[3] === null, `the exact decoder starts with the digests at entries 10.. (${exact?.init.digests})`);
  const asked = onmessage({ data: { kind: "ask", index: 13 } });
  await settle();
  check(w.asks.join() === "13" && w.fills.length === 1 && w.ends.length === 0, `the exact ask goes out beside the fill, which goes on (asks ${w.asks}, runs ${JSON.stringify(w.fills)}, ends ${w.ends})`);
  await w.serveOne();
  await asked;
  check(exact.decoding.map((m) => m.index).join() === "13" && !view.decoding.some((m) => m.index === 13), `entry 13 decodes on the exact decoder alone (${exact.decoding.map((m) => m.index)})`);
  check(w.fills.length === 1 && w.ends.length === 0 && w.asks.length === 1, `nothing of the fill is asked again (runs ${JSON.stringify(w.fills)}, asks ${w.asks})`);
  for (const m of exact.decoding.splice(0)) exact.onmessage({ data: { kind: "done", index: m.index } });
}
await anExactEntryIsAskedBesideTheFill();

/** The misses around held frames are asks, not one run: a run never crosses a frame the consumer holds. */
async function heldFramesEndARun() {
  const w = await wantWorld("held", { decode: false, decoders: 0 });
  await onmessage({ data: { kind: "want", indices: [1, 3, 5, 7, 9, 11, 13, 15] } });
  check(w.fills.length === 0 && w.asks.join() === "1,3,5,7", `the misses are asks (${w.asks}, runs ${JSON.stringify(w.fills)})`);
}
await heldFramesEndARun();

/**
 * A run's last frame landing before an earlier one does not issue the next run: that run would start at the earlier
 * frame, still in flight, and the server would send it twice. The next run starts past the run once its last owed frame
 * lands. Mutant: the next run issued when the run's `to` lands.
 */
async function theNextRunWaitsForTheRunsFrames() {
  const w = await wantWorld("run-landed", { decode: false, decoders: 0 });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 10 }, (_, i) => i) } });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 20 }, (_, i) => i) } });
  for (const i of [0, 1, 2, 3, 4, 5, 6, 7, 9]) w.onFill(frame(i));
  await settle();
  check(JSON.stringify(w.fills) === "[[0,9]]", `frame 9 before 8 issues no run (${JSON.stringify(w.fills)})`);
  w.onFill(frame(8));
  await settle();
  check(JSON.stringify(w.fills) === "[[0,9],[10,19]]", `frame 8 issues the run past it (${JSON.stringify(w.fills)})`);
}
await theNextRunWaitsForTheRunsFrames();

/** A run's frames landing in order are owed no more: none is asked again as it lands. Mutant: arrived's `wanted.delete` dropped. */
async function aLandedFrameIsNotAskedAgain() {
  const w = await wantWorld("landed-run", { decode: false, decoders: 0 });
  await onmessage({ data: { kind: "want", indices: [...Array(10).keys()] } });
  for (let i = 0; i < 10; i++) w.onFill(frame(i));
  await settle();
  check(JSON.stringify(w.fills) === "[[0,9]]" && w.asks.length === 0, `the run's frames are not asked again (runs ${JSON.stringify(w.fills)}, asks ${w.asks})`);
}
await aLandedFrameIsNotAskedAgain();

/** A run whose first frame lands last issues no run before it: that run would ask the first frame again. Mutant: `owes` from `i > from`. */
async function aRunsFirstFrameLandingLastIssuesNoRun() {
  const w = await wantWorld("run-first-last", { decode: false, decoders: 0 });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 10 }, (_, i) => i) } });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 20 }, (_, i) => i) } });
  for (let i = 1; i < 10; i++) w.onFill(frame(i));
  await settle();
  check(JSON.stringify(w.fills) === "[[0,9]]", `frame 0 still owed issues no run (${JSON.stringify(w.fills)})`);
  w.onFill(frame(0));
  await settle();
  check(JSON.stringify(w.fills) === "[[0,9],[10,19]]", `frame 0 issues the run past it (${JSON.stringify(w.fills)})`);
}
await aRunsFirstFrameLandingLastIssuesNoRun();

/** A second copy of a run's frame, landing after the next run is issued, issues that run no second time. Mutant: `owed &&` dropped. */
async function aFrameNoLongerOwedIssuesNoRun() {
  const w = await wantWorld("run-not-owed", { decode: false, decoders: 0 });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 10 }, (_, i) => i) } });
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 20 }, (_, i) => i) } });
  const run = w.onFill;
  for (let i = 0; i < 10; i++) run(frame(i));
  await settle();
  run(frame(9));
  await settle();
  check(JSON.stringify(w.fills) === "[[0,9],[10,19]]", `a frame not owed issues no run (${JSON.stringify(w.fills)})`);
}
await aFrameNoLongerOwedIssuesNoRun();

/** A run delivering 2–9 next, and a want headed by its 2nd frame (3), its 4th (5), its 5th (6) or one behind it (0): each is asked, which ends the run. */
async function aHeadPastTheRunsNextIsAsked() {
  const asked = [];
  for (const head of [3, 5, 6, 0]) {
    const w = await wantWorld(`head-${head}`, { decode: false, decoders: 0 });
    await onmessage({ data: { kind: "want", indices: [2, 3, 4, 5, 6, 7, 8, 9] } });
    await onmessage({ data: { kind: "want", indices: [head, ...[2, 3, 4, 5, 6, 7, 8, 9].filter((i) => i !== head)] } });
    if (w.asks.includes(head)) asked.push(head);
  }
  check(asked.join() === "3,5,6,0", `each head is asked (${asked})`);
}
await aHeadPastTheRunsNextIsAsked();

/**
 * A frame the ended run delivers after its record was forgotten stays wanted: it is asked in its turn, so every frame
 * of the want reaches the consumer though no new want is sent.
 */
async function aLateFrameOfAnEndedRunIsStillWanted() {
  const w = await wantWorld("late-ended", { decode: false, decoders: 0 });
  await onmessage({ data: { kind: "want", indices: [...Array(10).keys()] } });
  const run = w.onFill;
  run(frame(0));
  await settle();
  await onmessage({ data: { kind: "want", indices: [9, 8, 7, 6, 5, 4, 3, 2, 1] } });
  await w.serveOne();
  run(frame(1));
  await settle();
  while (w.owed.length) await w.serveOne();
  const got = new Set(posted.filter((m) => m.kind === "frame").map((m) => m.index));
  check(got.size === 10, `every frame of the want reaches the consumer (${[...got].sort((a, b) => a - b)})`);
}
await aLateFrameOfAnEndedRunIsStillWanted();

/**
 * A head the ended run had in flight crosses twice, once on the run and once on its ask: it is decoded and reaches
 * the consumer once, whichever lands first.
 */
async function aHeadThatCrossesTwiceIsDecodedOnce() {
  const made = keepingDecoders();
  const dispatched = () => made.flatMap((d) => d.decoding.map((m) => m.index));
  const w = await wantWorld("head-twice", { decoders: 2, perDecoder: 8, decoderWorker: "x" });
  await onmessage({ data: { kind: "want", indices: [...Array(10).keys()] } });
  const run = w.onFill;
  await onmessage({ data: { kind: "want", indices: [7, 8, 6, 9, 5, 4, 3, 2, 1, 0] } });
  check(w.asks.join() === "7", `the head is asked while the run is in flight (${w.asks})`);
  for (let i = 0; i <= 7; i++) run(frame(i));
  await settle();
  await w.serveOne();
  const sevens = dispatched().filter((i) => i === 7).length;
  check(sevens === 1, `frame 7 is dispatched to a decoder once, not ${sevens} times (${dispatched()})`);
  await answerAll(made);
}
await aHeadThatCrossesTwiceIsDecodedOnce();

/**
 * The lab's stamps leave the frames: no frame carries the start's stamps or the session's media reads, and the session's
 * `mediaReads` is read only when the telemetry is asked; that reply carries both, the start's stamps each taken in order.
 * Mutants: a frame stamped with `mediaReads` as it lands; the start's stamps carried on the first frame.
 */
async function theLabsStampsRideTheTelemetry() {
  const made = keepingDecoders();
  const decoding = () => made.flatMap((d) => d.decoding);
  let readsAsked = 0;
  const w = servedInOrder();
  const connect = globalThis.fakeTransport.connect;
  globalThis.fakeTransport.connect = async () => {
    const s = await connect();
    return { ...s, stats: () => ({ ...s.stats(), get mediaReads() { return (readsAsked += 1), 5; } }) };
  };
  const transport = "data:text/javascript,export const TransportSession = globalThis.fakeTransport; // lab-stamps";
  await import("./downloader.js?lab-stamps");
  await onmessage({ data: { kind: "start", config: { transport, survival: false, decoders: 1, perDecoder: 2, decoderWorker: "x" } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  posted.length = 0;
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  for (const i of [0, 1, 2]) w.onFill(frame(i));
  await settle();
  const stamped = decoding().filter((m) => "boot" in m.stamps || "mediaReads" in m.stamps).length;
  check(decoding().length === 2 && stamped === 0 && readsAsked === 0, `no frame carries the lab's stamps, no read counted per frame (${decoding().length} dispatched, ${stamped} stamped, ${readsAsked} reads asked)`);
  await onmessage({ data: { kind: "telemetry" } });
  const t = posted.find((m) => m.kind === "telemetry");
  const b = t?.boot ?? {};
  const order = ["downloaderEvaluated", "downloaderStart", "dialReceived", "dial", "sessionOpen", "firstIn"];
  const inOrder = order.every((k, j) => typeof b[k] === "number" && (j === 0 || b[order[j - 1]] <= b[k]));
  check(t?.mediaReads === 5 && readsAsked === 1, `the telemetry reads the session's media reads once (${t?.mediaReads}, ${readsAsked} asked)`);
  check(inOrder && b.decodersReady >= b.downloaderStart, `the telemetry's start stamps, in order (${JSON.stringify(b)})`);
  await answerAll(made);
}
await theLabsStampsRideTheTelemetry();

/** The run the dial carries, if any, and the asks after it, for a want that rides `start`. */
async function openingOf(name, config) {
  const w = { opening: null, asks: [] };
  globalThis.fakeTransport = {
    connect: async (_url, _hash, options) => ((w.opening = options.fill ? [options.fill.from, options.fill.to] : null), {
      requestFrame: (i) => (w.asks.push(i), new Promise(() => {})),
      stats: () => ({ closed: null, lastByteAt: performance.now() }),
      fillFrames() {},
      endStream: async () => {},
      close() {},
    }),
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
  await import(`./downloader.js?${name}`);
  await onmessage({ data: { kind: "start", config: { transport, survival: false, decode: false, decoders: 0, ...config } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  return w;
}

/**
 * A want shorter than D_min that ascends whole rides the dial as its run, as a fill does; one that does not ascend,
 * one with a gap, and any want once the session is up, stay asks.
 */
async function aShortWantRidesTheDial() {
  const one = await openingOf("short-one", { want: [0] });
  check(one.opening?.join() === "0,0" && one.asks.length === 0, `one frame rides the dial (${one.opening}, asks ${one.asks})`);
  const three = await openingOf("short-three", { want: [0, 1, 2] });
  check(three.opening?.join() === "0,2", `three ascending ride it (${three.opening})`);
  const down = await openingOf("short-down", { want: [2, 1, 0] });
  check(down.opening === null && down.asks.join() === "2,1,0", `a descending want stays asks (${down.opening}, asks ${down.asks})`);
  const gap = await openingOf("short-gap", { want: [1, 3] });
  check(gap.opening === null && gap.asks.join() === "1,3", `a gap stays asks (${gap.opening}, asks ${gap.asks})`);
  const after = await openingOf("short-after", {});
  await onmessage({ data: { kind: "want", indices: [5] } });
  check(after.opening === null && after.asks.join() === "5", `once the session is up a short want is an ask (${after.asks})`);
}
await aShortWantRidesTheDial();

/**
 * A dial that rode no run issues the run wanted once it opens, once: the reader's steps held behind it ask nothing twice. Twelve
 * steps behind a held first dial and behind a re-dial an ask started, in groups of 8 (one run) and frames alone (asks).
 */
async function aRunWaitingOnADialIsIssuedOnce() {
  for (const g of [8, 1]) for (const redial of [false, true]) {
    const w = { dials: 0, fills: [], asks: [], open: null, session: null };
    globalThis.fakeTransport = {
      connect: async () => {
        const s = (w.session = { closed: null });
        if (++w.dials === (redial ? 2 : 1)) await new Promise((r) => (w.open = r));
        return {
          requestFrame: (i) => (w.asks.push(i), new Promise(() => {})),
          stats: () => ({ closed: s.closed, lastByteAt: performance.now() }),
          fillFrames: (from, to) => w.fills.push(`${from}-${to}`),
          endStream: async () => {},
          close() {},
        };
      },
    };
    const name = `held-dial-steps-${g}-${redial}`;
    await import(`./downloader.js?${name}`);
    const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
    await onmessage({ data: { kind: "start", config: { transport, decode: false, decoders: 0, groupLength: g, frameCount: 96, survival: { stallMs: 60_000, redialMs: 1, tries: 2 } } } });
    const held = [onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } })];
    if (redial) {
      await held.pop();
      w.session.closed = "the path went";
      held.push(onmessage({ data: { kind: "ask", index: 40 } }));
    }
    await settle();
    for (let c = 40; c < 52; c++) {
      const order = wantOrder(c, 96, g, 1);
      held.push(onmessage({ data: { kind: "want", indices: order, decodeFirst: decodedCount(order, 16, g) } }));
      await settle();
    }
    w.open();
    for (let t = 0; t < 10; t++) await settle();
    const label = `${redial ? "a re-dial" : "the first dial"}, groups of ${g}`;
    check(new Set(w.fills).size === w.fills.length, `${label}: no run issued twice (${w.fills})`);
    check(new Set(w.asks).size === w.asks.length, `${label}: no frame asked twice (${w.asks})`);
    check(g === 1 || w.fills.join() === "48-63", `${label}: the steps' run is issued (${w.fills})`);
  }
}
await aRunWaitingOnADialIsIssuedOnce();


/**
 * A jump into a group, G = 1, 8 and 16, with no decoder state: the ask fetches the frame's whole group, and its keyframe
 * then each frame after it reach one decoder in index order; every frame of the group is posted, so a scroll through it
 * asks nothing more. docs/av1/adr-unit.md §3
 */
async function aJumpMidGroupDecodesFromItsKeyframe() {
  for (const g of [1, 8, 16]) {
    const fed = handFed();
    const made = handDecoders();
    const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // jump ${g}`;
    await import(`./downloader.js?jump-${g}`);
    await onmessage({ data: { kind: "start", config: { decoders: 3, perDecoder: 32, transport, decoderWorker: "x", survival: false, groupLength: g, frameCount: 40 } } });
    await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
    const key = 21 - (21 % g);
    const group = Array.from({ length: g }, (_, k) => key + k);
    await onmessage({ data: { kind: "ask", index: 21 } });
    check([...fed.asks.keys()].sort((x, y) => x - y).join() === group.join(), `G = ${g}: the jump to 21 asks its group ${group[0]}–${group.at(-1)} (${[...fed.asks.keys()]})`);
    // The wire may deliver the group out of order: the asked frame first, its keyframe last.
    for (const i of [21, ...group.filter((i) => i !== 21).reverse()]) fed.asks.get(i)?.(frame(i));
    const decoded = [];
    for (let k = 0; k < 4 * g; k++) {
      await settle();
      for (const [d, w] of made.entries()) {
        w.toConsumer = { postMessage: (m) => decoded.push(`${m.index}@${d}`) };
        if (w.decoding.length) w.finish();
      }
    }
    const on = new Set(decoded.map((x) => x.split("@")[1]));
    check(on.size === 1 && decoded.map((x) => x.split("@")[0]).join() === group.join(), `G = ${g}: one decoder decodes the group from its keyframe in order, and posts each frame (${decoded})`);
  }
}
await aJumpMidGroupDecodesFromItsKeyframe();

/**
 * A frame asked while the fill has it on the wire (the exact series asks so), and the run's copy and the ask's copy both
 * land: the frame is dispatched to a decoder once, not twice.
 */
async function aFrameAskedDuringAFillIsDecodedOnce() {
  const made = keepingDecoders();
  const dispatched = () => made.flatMap((d) => d.decoding.map((m) => m.index));
  const w = await wantWorld("ask-in-fill", { decoders: 2, perDecoder: 8, decoderWorker: "x" });
  await onmessage({ data: { kind: "want", indices: [...Array(10).keys()] } });
  const run = w.onFill;
  for (const i of [0, 1, 2]) run(frame(i));
  await onmessage({ data: { kind: "ask", index: 5 } });
  check(w.asks.join() === "5", `frame 5 is asked while the run is in flight (${w.asks})`);
  for (const i of [3, 4, 5]) run(frame(i));
  await settle();
  await w.serveOne();
  const fives = dispatched().filter((i) => i === 5).length;
  check(fives === 1, `frame 5 is dispatched to a decoder once, not ${fives} times (${dispatched()})`);
  await answerAll(made);
}
await aFrameAskedDuringAFillIsDecodedOnce();

/**
 * A level series (client/README.md §Deliveries): a rest reaches its decoder joined to its prefix, prefix
 * bytes first, whichever landed first; a prefix goes alone; a rest asked again finds the prefix still kept.
 */
async function aRestIsJoinedToItsPrefix() {
  const decoded = new Map();
  globalThis.Worker = class {
    postMessage(sent, transfer) {
      // As a worker's port does: the bytes move, the sender's copy detached.
      const m = sent.kind === "decode" ? structuredClone(sent, { transfer }) : sent;
      if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
      if (m.kind === "decode") {
        decoded.set(m.index, [...m.bytes].join());
        queueMicrotask(() => this.onmessage({ data: { kind: "done", index: m.index } }));
      }
    }
    terminate() {}
  };
  const w = await wantWorld("levels", { decoders: 1, perDecoder: 8, decoderWorker: "x", levels: { frames: 3, level: 1 } });
  await onmessage({ data: { kind: "want", indices: [...Array(6).keys()] } });
  const piece = (i, ...bytes) => ({ frameIndex: i, bytes: Uint8Array.from(bytes), timing: {} });
  // Frame 1's rest lands before its prefix, as a re-ask after a loss can make it.
  for (const f of [piece(0, 10, 11), piece(2, 30), piece(3, 12, 13), piece(4, 22), piece(1, 20, 21), piece(5, 31, 32)]) w.onFill(f);
  for (let k = 0; k < 4; k++) await settle();
  const got = [0, 1, 2, 3, 4, 5].map((i) => decoded.get(i)).join(" | ");
  check(got === "10,11 | 20,21 | 30 | 10,11,12,13 | 20,21,22 | 30,31,32", `prefixes alone, each rest after its prefix (${got})`);
  decoded.clear();
  await onmessage({ data: { kind: "ack", index: 4 } });
  await onmessage({ data: { kind: "ask", index: 4 } });
  while (w.owed.length) w.owed.shift()();
  for (let k = 0; k < 4; k++) await settle();
  check(decoded.get(4) === "20,21,0,0,0,0", `a rest asked again is joined to the kept prefix (${decoded.get(4)})`);
}
await aRestIsJoinedToItsPrefix();

/**
 * Ranked streams let a fill frame overtake the one before it: frame 3 is in hand while frame 2 is still on the wire
 * when a jump's ask ends the run. Frame 2 still lands, as the server finishes every stream it wrote; neither frame fails,
 * and the group reaches the decoder in order. On one stream (2 before 3) nothing fails either way.
 */
async function aFrameOvertakenWhenTheRunEndsStillDecodes() {
  for (const order of [[0, 1, 3], [0, 1, 2, 3]]) {
    const dispatched = [];
    globalThis.Worker = class {
      postMessage(m) {
        if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
        if (m.kind === "decode") {
          dispatched.push(m.index);
          setTimeout(() => this.onmessage({ data: { kind: "done", index: m.index, gen: m.gen } }));
        }
      }
      terminate() {}
    };
    const w = await wantWorld(`overtaken-${order.length}`, { decoders: 1, perDecoder: 8, decoderWorker: "x", groupLength: 8, frameCount: 64 });
    await onmessage({ data: { kind: "want", indices: [...Array(16).keys()] } });
    const run = w.onFill;
    for (const i of order) run(frame(i));
    await settle();
    await onmessage({ data: { kind: "want", indices: [...Array(8).keys()].map((k) => 48 + k) } });
    await w.serveOne();
    if (!order.includes(2)) run(frame(2));
    for (let k = 0; k < 10; k++) await settle();
    const failed = posted.filter((m) => m.kind === "failed");
    check(failed.length === 0, `${order}: no frame fails when the run ends (${failed.map((m) => `${m.index}: ${m.reason}`)})`);
    check(dispatched.slice(0, 4).join() === "0,1,2,3", `${order}: frames 0-3 reach the decoder in order (${dispatched})`);
  }
}
await aFrameOvertakenWhenTheRunEndsStillDecodes();

/**
 * The session is lost while frame 2, kept for frame 3 in hand, is still on the wire: the resumed session asks it again,
 * so 2 and 3 decode, and a scroll back over 0-15 leaves every frame decoded, even on one decoder. docs/queue/DECODE-FAIL-RANKED-REVIEW.md §B1
 */
async function aFrameKeptForItsSuccessorIsAskedAfterAResume() {
  for (const decoders of [1, 3]) {
    const dispatched = [];
    globalThis.Worker = class {
      postMessage(m) {
        if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
        if (m.kind === "decode") {
          dispatched.push(m.index);
          setTimeout(() => {
            this.onmessage({ data: { kind: "done", index: m.index, gen: m.gen } });
            onmessage({ data: { kind: "ack", index: m.index, gen: m.gen } });
          });
        }
      }
      terminate() {}
    };
    const sessions = [];
    globalThis.fakeTransport = {
      connect: async () => {
        const s = { closed: null, asks: [], owed: new Map(), onFill: null };
        sessions.push(s);
        return {
          requestFrame: (i) => new Promise((resolve, reject) => (s.asks.push(i), s.owed.set(i, { resolve, reject }))),
          stats: () => ({ closed: s.closed, lastByteAt: performance.now() }),
          fillFrames: (from, to, onFrame) => (s.fills = [...(s.fills ?? []), [from, to]], (s.onFill = onFrame)),
          endStream: async () => {},
          releaseWireBuffer() {},
          close() {},
        };
      },
    };
    const name = `kept-resumed-${decoders}`;
    const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
    await import(`./downloader.js?${name}`);
    const survival = { stallMs: 60_000, redialMs: 1, tries: 2 };
    await onmessage({ data: { kind: "start", config: { transport, survival, decoders, perDecoder: 8, decoderWorker: "x", groupLength: 8, frameCount: 64 } } });
    await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
    posted.length = 0;
    await onmessage({ data: { kind: "want", indices: [...Array(16).keys()] } });
    const [first] = sessions;
    for (const i of [0, 1, 3]) first.onFill(frame(i));
    await settle();
    await onmessage({ data: { kind: "want", indices: [...Array(8).keys()].map((k) => 48 + k) } });
    first.owed.get(48).resolve(frame(48));
    await settle();
    first.closed = { reason: "the peer went away" };
    first.owed.get(49).reject(new Error("the session closed"));
    for (let k = 0; k < 10 && sessions.length < 2; k++) await settle();
    const second = sessions[1];
    check(second?.asks.includes(2), `${decoders} decoders: the resumed session asks frame 2 again (${second?.asks})`);
    const serve = async () => {
      for (let k = 0; k < 40; k++) {
        for (const s of sessions.slice(1)) for (const [i, o] of s.owed) (s.owed.delete(i), o.resolve(frame(i)));
        const s = sessions.at(-1);
        for (const [from, to] of s.fills?.splice(0) ?? []) for (let i = from; i <= to; i++) s.onFill(frame(i));
        await settle();
      }
    };
    await serve();
    await onmessage({ data: { kind: "want", indices: [...Array(16).keys()] } });
    await serve();
    const failed = posted.filter((m) => m.kind === "failed");
    const decoded = new Set(dispatched);
    const missing = [...Array(16).keys()].filter((i) => !decoded.has(i));
    check(failed.length === 0, `${decoders} decoders: no frame fails (${failed.map((m) => `${m.index}: ${m.reason}`)})`);
    check(missing.length === 0, `${decoders} decoders: every frame of 0-15 is decoded after the scroll back (missing ${missing})`);
  }
}
await aFrameKeptForItsSuccessorIsAskedAfterAResume();

/** A frame of an ended run that no later frame in hand waits on is forgotten: a later want into its group runs it again, from the keyframe. */
async function anEndedFrameNothingWaitsOnIsAskedAgain() {
  const w = await wantWorld("ended-forgotten", { decode: false, decoders: 0, groupLength: 8, frameCount: 64 });
  await onmessage({ data: { kind: "want", indices: [...Array(16).keys()] } });
  for (const i of [0, 1]) w.onFill(frame(i));
  await onmessage({ data: { kind: "want", indices: [...Array(8).keys()].map((k) => 48 + k) } });
  while (w.owed.length) await w.serveOne();
  await onmessage({ data: { kind: "want", indices: [...Array(14).keys()].map((k) => 2 + k) } });
  check(JSON.stringify(w.fills) === "[[0,15],[0,15]]", `the ended frames 2-15 are in a second run (${JSON.stringify(w.fills)}, asks ${w.asks})`);
}
await anEndedFrameNothingWaitsOnIsAskedAgain();

// The cache of coded frames, on a stand-in OPFS: docs/client/evidence/cache-plan.md §11.6.
const XXH3 = new URL("../decode/wasm/built/xxh3/xxh3.wasm", import.meta.url);
const { existsSync, readFileSync } = await import("node:fs");
const { standInRoot, frameFile } = await import("./opfs-stand-in.mjs");
const { openCache } = await import("./cache.js");
globalThis.fetch = async (url) => new Response(readFileSync(String(url).replace(/^file:\/\//, "")));
const built = existsSync(XXH3);
if (!built) console.log(`SKIPPED: the cache's tests — no ${XXH3.pathname} (client/decode/wasm/build/build.sh)`);
const series = { key: "https://x.invalid/s", identity: "the series' metadata" };
const tick = async (n = 5) => { for (let k = 0; k < n; k++) await settle(); };

/** A store holding `indices` already, as a reopen finds it. */
async function storeHolding(indices, root = standInRoot()) {
  const c = await openCache(series, { root: async () => root });
  for (const i of indices) await c.write(i, frame(i).bytes);
  return root;
}

/** Decoder stand-ins that finish a frame with the check's verdict the test names, or fail it. */
function keepingDecoders() {
  const made = [];
  globalThis.Worker = class {
    constructor() {
      this.decoding = [];
      made.push(this);
    }
    postMessage(m) {
      if (m.kind === "init") queueMicrotask(() => this.onmessage({ data: { kind: "ready" } }));
      if (m.kind === "decode") this.decoding.push(m);
    }
    finish(exact = true) {
      const m = this.decoding.shift();
      this.onmessage({ data: { kind: "done", index: m.index, exact, bytes: m.bytes } });
      return m;
    }
    fail() {
      const m = this.decoding.shift();
      this.onmessage({ data: { kind: "failed", index: m.index, reason: "the stand-in's decode failed", bytes: m.bytes } });
    }
    crash() {
      this.onerror({ message: "the stand-in crashed", preventDefault() {} });
    }
    terminate() {
      this.terminated = true;
    }
  };
  return made;
}

/** A downloader with the cache on `root`; `start` is not awaited before the dial, as the page sends them. */
async function cacheWorld(name, root, config = {}) {
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 4, storage: { getDirectory: async () => root } }, configurable: true });
  globalThis.postMessage = record;
  const w = servedInOrder();
  w.opening = null;
  const connect = globalThis.fakeTransport.connect;
  globalThis.fakeTransport.connect = async (url, hash, options) => ((w.opening = options.fill ? [options.fill.from, options.fill.to] : null), connect(url, hash, options));
  const made = keepingDecoders();
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // cache ${name}`;
  await import(`./downloader.js?cache-${name}`);
  const started = onmessage({ data: { kind: "start", config: { transport, survival: false, decoders: 1, perDecoder: 1, decoderWorker: "x", cache: series, ...config } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await started;
  const atOpen = posted.splice(0).filter((m) => m.kind === "kept");
  const dispatched = () => made.flatMap((d) => d.decoding.map((m) => m.index));
  const ack = (m) => onmessage({ data: { kind: "ack", index: m.index } });
  return { w, made, dispatched, ack, atOpen, failed: () => posted.filter((m) => m.kind === "failed") };
}

/**
 * Test 1: a frame kept, acknowledged and wanted again is dispatched from the cache with no ask, and as a head it is
 * read at ask priority, ahead of fill frames already waiting for the decoder. Mutants: `serveWant` ignores the cache;
 * every read at `fill`.
 */
async function aKeptFrameWantedAgainIsNotAsked() {
  const { w, made, ack } = await cacheWorld("again", await storeHolding([0]));
  await onmessage({ data: { kind: "want", indices: [10, 11, 12, 13, 14, 15] } });
  for (const i of [10, 11, 12]) w.onFill(frame(i));
  await tick();
  await onmessage({ data: { kind: "want", indices: [0, 10, 11, 12, 13, 14, 15] } });
  await tick();
  await ack(made[0].finish());
  await tick();
  check(made[0].decoding[0]?.index === 0, `the kept head is dispatched before the queued fill frames 11, 12 (${made[0].decoding.map((m) => m.index)})`);
  check(!w.asks.includes(0) && !w.fills.some(([a, b]) => a <= 0 && 0 <= b), `frame 0 is not asked (asks ${w.asks}, runs ${JSON.stringify(w.fills)})`);
  await answerAll(made);
}
if (built) await aKeptFrameWantedAgainIsNotAsked();

/**
 * Test 2: a want that moves into a group whose keyframe is kept reads the keyframe and asks the wire for the rest, and
 * the keyframe reaches the decoder first. Mutant: `serveWant` ignores the cache.
 */
async function aKeptKeyframeIsNotAskedAgain() {
  const { w, made, dispatched } = await cacheWorld("keyframe", await storeHolding([8]), { groupLength: 8, frameCount: 16, perDecoder: 8 });
  await onmessage({ data: { kind: "want", indices: [9] } });
  await tick();
  const wire = [...w.asks, ...w.fills.flatMap(([a, b]) => Array.from({ length: b - a + 1 }, (_, k) => a + k))].sort((a, b) => a - b);
  check(wire.join() === "9,10,11,12,13,14,15", `the wire carries 9-15 alone (${wire})`);
  check(dispatched()[0] === 8, `the kept keyframe is dispatched first (${dispatched()})`);
  await answerAll(made);
}
if (built) await aKeptKeyframeIsNotAskedAgain();

/** A want of kept frames asks nothing and dispatches each. Mutant: `serveKept` ignores the cache. */
async function aWantOfKeptFramesAsksNothing() {
  const { w, made, dispatched, ack } = await cacheWorld("fill", await storeHolding([0, 1, 2, 3]));
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  const seen = [];
  for (let k = 0; k < 4; k++) {
    await tick();
    seen.push(...dispatched());
    if (made[0].decoding.length) await ack(made[0].finish());
  }
  check(w.fills.length === 0 && w.asks.length === 0, `nothing asked (runs ${JSON.stringify(w.fills)}, asks ${w.asks})`);
  check(seen.join() === "0,1,2,3", `each kept frame dispatched (${seen})`);
}
if (built) await aWantOfKeptFramesAsksNothing();

/**
 * A return to kept frames while an earlier run still lands: the landed frame the want has left waits for a decoder until
 * the want's frames are decoded, so it does not share the cores with them; an ask does not wait. Mutants: `pump` ignores
 * `waitsForWant`; no `decoded` mark; asks wait too.
 */
async function aLeftFrameWaitsForTheWant() {
  const { w, made, dispatched, ack } = await cacheWorld("left", await storeHolding([0, 1, 2, 3]), { groupLength: 4, frameCount: 16, decoders: 2 });
  await onmessage({ data: { kind: "want", indices: [8, 9, 10, 11] } });
  w.onFill(frame(8));
  await tick();
  const first = made.find((d) => d.decoding.length);
  await ack(first.finish());
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  await tick();
  w.onFill(frame(9));
  await tick();
  check(!dispatched().includes(9), `frame 9 waits while 0 to 3 decode (${dispatched()})`);
  for (let k = 0; k < 4; k++) {
    const d = made.find((x) => x.decoding.some((m) => m.index < 4));
    if (d) await ack(d.finish());
    await tick();
  }
  check(dispatched().includes(9), `frame 9 is dispatched once they are decoded (${dispatched()})`);
  const asked = await cacheWorld("left-asked", await storeHolding([0, 1, 2, 3]), { groupLength: 4, frameCount: 16, decoders: 2 });
  await onmessage({ data: { kind: "want", indices: [8, 9, 10, 11] } });
  asked.w.onFill(frame(8));
  await tick();
  await asked.ack(asked.made.find((d) => d.decoding.length).finish());
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  await tick();
  asked.w.onFill(frame(9));
  await onmessage({ data: { kind: "ask", index: 9 } });
  await tick();
  check(asked.dispatched().includes(9), `frame 9, asked, does not wait (${asked.dispatched()})`);
  await answerAll(made);
  await answerAll(asked.made);
}
if (built) await aLeftFrameWaitsForTheWant();

/**
 * At G = 8, a want from frame 3 that a decoder had taken on, run only after that decoder is lost, restarts the group
 * from its keyframe: frames 0-2, kept, are read from the cache and the run asks 3-7 alone. Mutant: `addToFill` ignores
 * the cache.
 */
async function aGroupRestartedReadsItsKeptFrames() {
  const { w, made, ack } = await cacheWorld("restart", standInRoot(), { groupLength: 8, frameCount: 16, decoders: 2, perDecoder: 8, askDepth: 1 });
  await onmessage({ data: { kind: "want", indices: [0] } });
  await tick();
  for (const i of [0, 1, 2]) w.onFill(frame(i));
  await tick();
  for (let k = 0; k < 3; k++) await ack(made[0].finish());
  await onmessage({ data: { kind: "want", indices: [8] } });
  await tick();
  // Frame 8's ask stays owed, so the want from 3, taken on by decoder 0, is not run yet.
  await onmessage({ data: { kind: "want", indices: [3] } });
  await tick();
  made[0].crash();
  await tick();
  await w.serveOne();
  await tick();
  check(JSON.stringify(w.fills) === "[[0,7],[3,7]]", `the run after the loss asks 3-7 alone (runs ${JSON.stringify(w.fills)})`);
  check(made[1].decoding.map((m) => m.index).join() === "0,1,2", `0-2 read from the cache and dispatched (${made[1].decoding.map((m) => m.index)})`);
  await answerAll(made);
}
if (built) await aGroupRestartedReadsItsKeptFrames();

/**
 * A frame goes to its decoder with no copy taken; the cache's copy is taken from the bytes the decoder hands back, the
 * frame's own length out of a ring buffer larger than it. Mutants: `dispatch` copies again; the copy taken of the
 * whole buffer; the buffer back to the ring before the copy.
 */
async function theCopyIsTakenOnceDecoded() {
  const root = standInRoot();
  const { w, made, ack } = await cacheWorld("copy-once-decoded", root, { perDecoder: 2, askDepth: 1 });
  await onmessage({ data: { kind: "want", indices: [0, 1] } });
  const f = { frameIndex: 0, bytes: new Uint8Array(new ArrayBuffer(64), 0, 4).fill(7), timing: {} };
  let copies = 0;
  const slice = f.bytes.slice.bind(f.bytes);
  f.bytes.slice = (...a) => (copies++, slice(...a));
  w.onFill(f);
  w.onFill(frame(1));
  await tick();
  check(made[0].decoding[0]?.bytes === f.bytes && copies === 0, `the wire's bytes posted, no copy taken (${copies})`);
  await ack(made[0].finish());
  await ack(made[0].finish());
  for (let k = 0; k < 4; k++) await tick();
  check(copies === 1, `one copy once decoded (${copies})`);
  const kept = await frameFile(root, series.key, 0).catch(() => null);
  check(kept?.bytes.length === 4 + 8 && kept.bytes.subarray(0, 4).every((b) => b === 7), `the frame's 4 bytes kept, not the buffer's 64 (${kept?.bytes.length})`);
}
if (built) await theCopyIsTakenOnceDecoded();

/**
 * Test 3: a decoder lost holding frames asks them of the wire again, one ask each, as with no cache: their bytes went
 * with it and no copy was taken; at G = 8, a mid-group frame whose predecessor was acknowledged is re-dispatched after
 * its keyframe, the keyframe from the cache, only the lost frame asked. Mutants: `again()` never asks; the keyframe
 * re-recorded over its record.
 */
async function aLostDecoderAsksItsFramesAgain() {
  const one = await cacheWorld("lost", standInRoot(), { perDecoder: 2, askDepth: 1 });
  await onmessage({ data: { kind: "want", indices: [0, 1] } });
  one.w.onFill(frame(0));
  one.w.onFill(frame(1));
  await tick();
  one.made[0].crash();
  await tick();
  check(one.w.asks.join() === "0,1", `both frames asked again, once each (asks ${one.w.asks})`);
  await one.w.serveOne();
  await one.w.serveOne();
  check(one.made[1]?.decoding.map((m) => m.index).join() === "0,1", `both dispatched to the new decoder (${one.made[1]?.decoding.map((m) => m.index)})`);
  const both = await cacheWorld("lost-group", standInRoot(), { perDecoder: 2, groupLength: 8, frameCount: 8, askDepth: 1 });
  await onmessage({ data: { kind: "want", indices: [0, 1] } });
  both.w.onFill(frame(0));
  both.w.onFill(frame(1));
  await tick();
  both.made[0].crash();
  await tick();
  check(both.w.asks.join() === "0,1", `G = 8: a keyframe lost with its group is asked once (asks ${both.w.asks})`);
  const g = await cacheWorld("lost-mid", standInRoot(), { perDecoder: 2, groupLength: 8, frameCount: 8, askDepth: 1 });
  await onmessage({ data: { kind: "want", indices: [0] } });
  g.w.onFill(frame(0));
  g.w.onFill(frame(1));
  await tick();
  await g.ack(g.made[0].finish());
  g.made[0].crash();
  await tick();
  check(g.w.asks.join() === "1" && g.made[1]?.decoding.map((m) => m.index).join() === "0", `G = 8: the keyframe read from the cache, frame 1 asked (asks ${g.w.asks}, ${g.made[1]?.decoding.map((m) => m.index)})`);
  await g.w.serveOne();
  check(g.failed().length === 0 && g.made[1]?.decoding.map((m) => m.index).join() === "0,1", `G = 8: frame 1 re-dispatched after its keyframe (${g.made[1]?.decoding.map((m) => m.index)}, ${g.failed().map((m) => `${m.index}: ${m.reason}`)})`);
  for (const world of [one, both, g]) await answerAll(world.made);
}
if (built) await aLostDecoderAsksItsFramesAgain();

/**
 * Test 4: a decode `true` or `unchecked` is kept; `false` and a failed decode are not; an `unchecked` frame whose stored
 * byte is flipped reads as a miss and is asked once. Mutants: keep on any `done`; keep on `true` only.
 * (Keeping `unchecked`: provisional, cache-plan.md §11.11 question 3.)
 */
async function whatIsKept() {
  const root = standInRoot();
  const { w, made, ack } = await cacheWorld("kept", root, { perDecoder: 4 });
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  for (const i of [0, 1, 2, 3]) w.onFill(frame(i));
  await tick();
  await ack(made[0].finish(true));
  await ack(made[0].finish("unchecked"));
  await ack(made[0].finish(false));
  made[0].fail();
  await tick();
  const kept = await openCache(series, { root: async () => root });
  const held = [0, 1, 2, 3].filter((i) => kept.has(i));
  check(held.join() === "0,1", `frames 0 (true) and 1 (unchecked) kept, 2 (false) and 3 (failed) not (${held})`);
  const file = await frameFile(root, series.key, 1).catch(() => null);
  if (file) file.bytes[0] ^= 1;
  const again = await cacheWorld("kept-flipped", root);
  await onmessage({ data: { kind: "want", indices: [1] } });
  await tick();
  check(w !== again.w && again.w.asks.join() === "1", `a flipped kept frame is asked once (${again.w.asks})`);
}
if (built) await whatIsKept();

/**
 * A kept copy reaches the disk only once nothing is owed, queued or decoding, so no write shares the fill's time; until
 * then a want of it reads the pending copy and asks nothing. Mutant: the cache's writes do not wait.
 */
async function writesWaitForTheFill() {
  const root = standInRoot();
  const { w, made, ack } = await cacheWorld("quiet", root);
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  w.onFill(frame(0));
  w.onFill(frame(1));
  await tick();
  await ack(made[0].finish());
  await tick();
  const during = await openCache(series, { root: async () => root });
  check(!during.has(0), "frame 0 is not on disk while 1 decodes and 2, 3 are owed");
  await onmessage({ data: { kind: "want", indices: [0] } });
  await tick();
  check(!w.asks.includes(0), `a want of frame 0 meanwhile asks nothing (${w.asks})`);
  w.onFill(frame(2));
  w.onFill(frame(3));
  for (let k = 0; k < 6; k++) {
    await tick();
    if (made[0].decoding.length) await ack(made[0].finish());
  }
  await tick();
  const after = await openCache(series, { root: async () => root });
  check([0, 1, 2, 3].every((i) => after.has(i)), `once the fill ends, every frame is on disk (${[0, 1, 2, 3].filter((i) => after.has(i))})`);
}
if (built) await writesWaitForTheFill();

/**
 * Tests 9 and 10: an `ask` of a kept, acknowledged frame asks nothing: the exact frame pressed twice (`true`), and a
 * page-view miss of an AV1 view frame (`unchecked`). Mutants: `askFor` ignores the cache; keep on `true` only.
 */
async function aSecondAskOfAKeptFrameAsksNothing() {
  for (const exact of [true, "unchecked"]) {
    const { w, made, ack } = await cacheWorld(`ask-${exact}`, standInRoot());
    await onmessage({ data: { kind: "ask", index: 5 } });
    await w.serveOne();
    await ack(made[0].finish(exact));
    await tick();
    await onmessage({ data: { kind: "ask", index: 5 } });
    await tick();
    check(w.asks.join() === "5" && made[0].decoding[0]?.index === 5, `exact ${exact}: the second ask reads frame 5 (asks ${w.asks}, decoding ${made[0].decoding.map((m) => m.index)})`);
    await answerAll(made);
  }
}
if (built) await aSecondAskOfAKeptFrameAsksNothing();

/**
 * Test 11: a want repeated while a read is in flight asks nothing. Mutant: no `reading` state (the record made when
 * the read resolves).
 */
async function aReadInFlightIsOwned() {
  const root = await storeHolding([0]);
  const file = await frameFile(root, series.key, 0);
  const gate = Promise.withResolvers();
  const getFile = file.getFile.bind(file);
  file.getFile = async () => (await gate.promise, getFile());
  const { w, made, dispatched } = await cacheWorld("in-flight", root);
  await onmessage({ data: { kind: "want", indices: [0] } });
  await onmessage({ data: { kind: "want", indices: [0] } });
  await tick();
  check(w.asks.length === 0 && w.fills.length === 0, `frame 0, being read, is not asked (asks ${w.asks}, runs ${JSON.stringify(w.fills)})`);
  gate.resolve();
  await tick();
  check(dispatched().join() === "0", `the read, resolved, is dispatched once (${dispatched()})`);
  await answerAll(made);
}
if (built) await aReadInFlightIsOwned();

/** An exact frame decoded exact is kept, and asked again it is read from the cache, never of the wire. Mutants: no copy kept; the cache not read. */
async function anExactFrameIsKeptAndReadAgain() {
  const { w, made } = await cacheWorld("exact", standInRoot());
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16)] } });
  await tick();
  const exact = made.at(-1);
  const asked = onmessage({ data: { kind: "ask", index: 10 } });
  await tick();
  await w.serveOne();
  await asked;
  exact.finish(true);
  await tick(20);
  check(posted.some((m) => m.kind === "cached" && m.index === 10 && m.kept), `the exact frame is kept (${JSON.stringify(posted.filter((m) => m.kind === "cached"))})`);
  void onmessage({ data: { kind: "ask", index: 10 } });
  await tick(20);
  check(w.asks.join() === "10" && exact.decoding.length === 1 && exact.decoding[0].index === 10, `asked again it is read, not asked (asks ${w.asks}, decoding ${exact.decoding.map((m) => m.index)})`);
  await answerAll(made);
}
if (built) await anExactFrameIsKeptAndReadAgain();

/** A kept exact frame whose decode fails leaves the cache: asked again it is asked of the wire, not read from the bad copy. Mutant: no drop. */
async function aKeptExactFrameThatFailsIsNotReadAgain() {
  const { w, made, failed } = await cacheWorld("exact-failed-kept", standInRoot());
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16)] } });
  await tick();
  const exact = made.at(-1);
  const asked = onmessage({ data: { kind: "ask", index: 10 } });
  await tick();
  await w.serveOne();
  await asked;
  exact.finish(true);
  await tick(20);
  void onmessage({ data: { kind: "ask", index: 10 } });
  await tick(20);
  exact.fail();
  await tick(20);
  check(failed().filter((m) => m.index === 10).length === 1, `the kept copy's failed decode is failed to the consumer (${JSON.stringify(failed())})`);
  void onmessage({ data: { kind: "ask", index: 10 } });
  await tick(20);
  check(w.asks.join() === "10,10", `asked a third time it is asked of the wire (asks ${w.asks}, decoding ${exact.decoding.map((m) => m.index)})`);
  await onmessage({ data: { kind: "close" } });
}
if (built) await aKeptExactFrameThatFailsIsNotReadAgain();

/**
 * Test 12 and C1: a reopen whose wanted frames are all kept dials with no opening run, and an empty store's first dial
 * carries the want's. Mutants: `start` sets the want before the open; `dial` does not await the open.
 */
async function theOpeningRunAsksNothingKept() {
  const reopen = await cacheWorld("reopen", await storeHolding([0, 1, 2, 3]), { want: [0, 1, 2, 3] });
  check(reopen.w.opening === null && reopen.w.asks.length === 0, `a reopen dials with no run (${reopen.w.opening}, asks ${reopen.w.asks})`);
  const empty = await cacheWorld("first", standInRoot(), { want: [0, 1, 2, 3] });
  check(empty.w.opening?.join() === "0,3", `an empty store's first dial carries the run 0-3 (${empty.w.opening})`);
  for (const world of [reopen, empty]) await answerAll(world.made);
}
if (built) await theOpeningRunAsksNothingKept();

/**
 * `?strip=1`'s kept frames: the store's at the open, before the first frame; each write, kept as the store took it; a
 * read the store refused, dropped. Mutants: no `kept` at the open; `cached` always kept; no `uncached` on a refused read.
 */
async function theConsumerHearsWhatIsKept() {
  const reopen = await cacheWorld("strip-open", await storeHolding([0, 2]));
  check(reopen.atOpen.length === 1 && reopen.atOpen[0].indices.sort().join() === "0,2", `kept at the open (${JSON.stringify(reopen.atOpen)})`);
  const { w, made, ack } = await cacheWorld("strip-write", standInRoot(), { askDepth: 1 });
  await onmessage({ data: { kind: "want", indices: [7] } });
  w.onFill(frame(7));
  await tick();
  ack(made[0].finish());
  await tick();
  const cached = posted.filter((m) => m.kind === "cached");
  check(cached.length === 1 && cached[0].index === 7 && cached[0].kept === true, `frame 7 kept on its write (${JSON.stringify(cached)})`);
  const root = await storeHolding([3]);
  (await frameFile(root, series.key, 3)).bytes[0] ^= 1;
  await cacheWorld("strip-refused", root);
  await onmessage({ data: { kind: "want", indices: [3] } });
  await tick();
  check(posted.some((m) => m.kind === "uncached" && m.index === 3), `a refused read leaves the consumer's kept (${JSON.stringify(posted.map((m) => m.kind))})`);
}
if (built) await theConsumerHearsWhatIsKept();

/**
 * A cache that cannot open (its hasher's fetch refused) leaves the series to the wire: nothing kept, the wanted frame
 * decoded, nothing failed. Mutant: the open's `.catch` removed from `start`.
 */
async function aCacheThatCannotOpenLeavesTheWire() {
  const served = globalThis.fetch;
  globalThis.fetch = async () => { throw new TypeError("the stand-in refused the fetch"); };
  const { w, made, ack, dispatched, atOpen, failed } = await cacheWorld("unopened", standInRoot()).finally(() => (globalThis.fetch = served));
  await onmessage({ data: { kind: "want", indices: [0] } });
  check(w.asks.join() === "0" && atOpen.length === 0, `frame 0 asked of the wire, nothing kept (asks ${w.asks}, kept ${atOpen.length})`);
  if (!w.owed.length) return;
  await w.serveOne();
  await tick();
  check(dispatched().join() === "0", `frame 0 decoded (${dispatched()})`);
  ack(made[0].finish());
  await tick();
  check(failed().length === 0 && !posted.some((m) => m.kind === "cached"), `nothing failed, nothing cached (${JSON.stringify(posted.map((m) => m.kind))})`);
}
if (built) await aCacheThatCannotOpenLeavesTheWire();

// Keep-ahead, `?preset=wider`: docs/client/evidence/ask-model.md §12.1. The clock is the test's, so a run's goodput is known.
const realNow = performance.now.bind(performance);
let clock = 0;
const ranges = (fills) => fills.map(([a, b]) => (a === b ? `${a}` : `${a}-${b}`)).join();
const cachedAhead = () => posted.filter((m) => m.kind === "cached" && m.ahead).map((m) => m.index);

/** A series of 40 single frames wanted from 0, its first 10 decoded, the opening run's 10 frames 2 s apart: G·T is five frames. */
async function keepAheadWorld(name, root = standInRoot(), { decodeFirst = 10, ...config } = {}) {
  const world = await cacheWorld(name, root, { keepMs: 10_000, perDecoder: 10, ...config });
  performance.now = () => clock;
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 40 }, (_, i) => i), decodeFirst } });
  for (let i = 0; i < decodeFirst; i++) {
    clock = 1000 + 2000 * i;
    world.w.onFill(frame(i));
  }
  await tick();
  return world;
}

/**
 * Test K1: the keep part starts once the decode part has arrived, asks one frame a run, the next at the last one's end,
 * and stops at G·T: 36 bytes over 18 s, 10 s of it 20 bytes, five 4-byte frames. Its frames are kept, never dispatched.
 * Mutants: kept frames decoded; no wait for the run on the wire; no G·T bound.
 */
async function theKeepPartIsKeptAGroupARun() {
  const { w, made, dispatched } = await keepAheadWorld("keep-runs");
  check(ranges(w.fills) === "0-9,10", `the opening run, then one run of frame 10 (${ranges(w.fills)})`);
  for (let i = 10; i < 15; i++) {
    clock += 100;
    w.onFill(frame(i));
    await tick();
  }
  check(ranges(w.fills) === "0-9,10,11,12,13,14", `one frame a run, up to G·T (${ranges(w.fills)})`);
  check(dispatched().every((i) => i < 10), `no kept frame dispatched (${dispatched()})`);
  check(cachedAhead().join() === "10,11,12,13,14", `frames 10-14 kept (${cachedAhead()})`);
  performance.now = realNow;
  await answerAll(made);
}
if (built) await theKeepPartIsKeptAGroupARun();

/** Test K7: under `keepMs` Infinity, the whole series preset, the keep part runs past G·T to the series' end, still one frame a run and kept. Mutant: the G·T bound kept. */
async function theWholeSeriesKeepsToTheEnd() {
  const { w, made, dispatched } = await keepAheadWorld("keep-whole", standInRoot(), { keepMs: Infinity });
  for (let i = 10; i < 40; i++) {
    clock += 100;
    w.onFill(frame(i));
    await tick();
  }
  check(w.fills.length === 31 && w.fills.at(-1).join() === "39,39", `one run a frame to frame 39 (${ranges(w.fills)})`);
  check(dispatched().every((i) => i < 10), `no kept frame dispatched (${dispatched()})`);
  check(cachedAhead().length === 30, `frames 10-39 kept (${cachedAhead()})`);
  performance.now = realNow;
  await answerAll(made);
}
if (built) await theWholeSeriesKeepsToTheEnd();

/** Test K6: in groups of 4, the keep part asks a whole group a run, the next only once its last frame is here. Mutant: no wait for the run on the wire. */
async function theKeepPartAsksAWholeGroupARun() {
  const { w, made } = await keepAheadWorld("keep-groups", standInRoot(), { decodeFirst: 8, groupLength: 4, frameCount: 40 });
  for (let i = 8; i < 12; i++) {
    clock += 100;
    w.onFill(frame(i));
    await tick();
  }
  check(ranges(w.fills) === "0-7,8-11,12-15", `one group a run (${ranges(w.fills)})`);
  performance.now = realNow;
  await answerAll(made);
}
if (built) await theKeepPartAsksAWholeGroupARun();

/**
 * Test K2: a keep-part frame the decode part wants by its arrival is decoded, not kept; one kept earlier is read and
 * dispatched, never asked. Mutants: every keep-part frame kept; kept frames not read for the decode part.
 */
async function aKeptFrameTheReaderReachesIsReadNotAsked() {
  const { w, made, dispatched } = await keepAheadWorld("keep-reached");
  while (made[0].decoding.length) made[0].finish();
  w.onFill(frame(10));
  await tick();
  await onmessage({ data: { kind: "want", indices: [10, 11, 12, 13], decodeFirst: 4 } });
  w.onFill(frame(11));
  await tick();
  check(dispatched().includes(10) && dispatched().includes(11), `10 read from the cache and 11 decoded on arrival (${dispatched()})`);
  check(cachedAhead().join() === "10", `only frame 10 kept ahead (${cachedAhead()})`);
  check(!w.asks.includes(10) && w.fills.filter(([a, b]) => a <= 10 && 10 <= b).length === 1, `frame 10 not asked again (asks ${w.asks}, runs ${ranges(w.fills)})`);
  performance.now = realNow;
  await answerAll(made);
}
if (built) await aKeptFrameTheReaderReachesIsReadNotAsked();

/**
 * Test K3: a kept frame is written to disk while the keep part's next run is on the wire, once the decode part owes
 * nothing and no decoder is busy. Mutant: quiet waits for the keep part too.
 */
async function aKeptFrameIsWrittenDuringTheKeepPart() {
  const root = standInRoot();
  const { w, made, ack } = await keepAheadWorld("keep-quiet", root);
  while (made[0].decoding.length) await ack(made[0].finish());
  w.onFill(frame(10));
  await tick(10);
  const seen = await openCache(series, { root: async () => root });
  check(ranges(w.fills).endsWith("10,11") && seen.has(10), `frame 10 on disk while frame 11 is on the wire (runs ${ranges(w.fills)})`);
  performance.now = realNow;
}
if (built) await aKeptFrameIsWrittenDuringTheKeepPart();

/**
 * Test K4: a kept frame whose decode fails leaves the cache and is asked of the wire once; failing again, it fails by
 * name. Mutant: the failure is final at once.
 */
async function aKeptFrameThatFailsItsDecodeIsAskedOnce() {
  const { w, made, failed } = await keepAheadWorld("keep-fails");
  while (made[0].decoding.length) made[0].finish();
  w.onFill(frame(10));
  await tick();
  await onmessage({ data: { kind: "want", indices: [10], decodeFirst: 1 } });
  await tick();
  made[0].fail();
  await tick();
  check(w.asks.join() === "10" && failed().length === 0, `asked once, not failed (asks ${w.asks}, failed ${failed().map((m) => m.index)})`);
  check(posted.some((m) => m.kind === "uncached" && m.index === 10), "the consumer told frame 10 is no longer kept");
  await w.serveOne();
  made[0].fail();
  await tick();
  check(w.asks.join() === "10" && failed().some((m) => m.index === 10), `the second failure is final (asks ${w.asks}, failed ${failed().map((m) => m.index)})`);
  performance.now = realNow;
}
if (built) await aKeptFrameThatFailsItsDecodeIsAskedOnce();

/** Test K5: a keep-part run the wire refuses fails nothing the view sees, and is not asked by the keep part again. Mutant: a keep frame fails as any frame. */
async function aRefusedKeepRunIsDropped() {
  const { w, made, failed } = await keepAheadWorld("keep-refused");
  w.onFillError(10, "refused");
  await tick();
  check(failed().length === 0, `nothing failed to the view (${failed().map((m) => m.index)})`);
  check(ranges(w.fills) === "0-9,10,11", `frame 10 not asked again, 11 next (${ranges(w.fills)})`);
  performance.now = realNow;
  await answerAll(made);
}
if (built) await aRefusedKeepRunIsDropped();

/**
 * Test K7: where the cache keeps in memory, a kept frame larger than the room left stops the keep part: it is asked
 * once and nothing after it. 20 MiB frames, frame 21 40 MiB with 36 MiB of room. Mutant: the keep part goes on.
 */
async function aFrameTheCacheCannotKeepStopsTheKeepPart() {
  const MiB = 2 ** 20;
  const sized = (i) => ({ frameIndex: i, bytes: new Uint8Array(i === 21 ? 40 * MiB : 20 * MiB), timing: {} });
  const refused = { getDirectoryHandle: async () => { throw new DOMException("refused", "SecurityError"); } };
  const { w, made } = await cacheWorld("keep-full", refused, { keepMs: 10_000, perDecoder: 10 });
  performance.now = () => clock;
  await onmessage({ data: { kind: "want", indices: Array.from({ length: 40 }, (_, i) => i), decodeFirst: 10 } });
  for (let i = 0; i < 22; i++) {
    clock += 100;
    w.onFill(sized(i));
    await tick();
  }
  check(ranges(w.fills) === "0-9,10,11,12,13,14,15,16,17,18,19,20,21", `frame 21 asked once, nothing after it (${ranges(w.fills)})`);
  const told = posted.filter((m) => m.kind === "cached" && m.index >= 20).map((m) => `${m.index}:${m.kept}`);
  check(told.join() === "20:true,21:false", `the consumer told 20 kept and 21 not (${told})`);
  performance.now = realNow;
  await answerAll(made);
}
if (built) await aFrameTheCacheCannotKeepStopsTheKeepPart();

/**
 * Test K9: a kept frame whose write to disk fails without filling the store is not asked again by the keep part.
 * Mutant: the keep part asks a frame it asked once.
 */
async function aFrameWhoseWriteFailsIsAskedOnce() {
  const root = standInRoot();
  const { w, made, ack } = await keepAheadWorld("keep-write-fails", root);
  const dir = await (await root.getDirectoryHandle("coded")).getDirectoryHandle(encodeURIComponent(series.key));
  dir.getFileHandle = async () => ({ createWritable: async () => { throw new DOMException("locked", "NoModificationAllowedError"); } });
  while (made[0].decoding.length) await ack(made[0].finish());
  for (let i = 10; i < 15; i++) {
    clock += 100;
    w.onFill(frame(i));
    await tick(10);
  }
  check(ranges(w.fills) === "0-9,10,11,12,13,14", `each frame asked once (${ranges(w.fills)})`);
  performance.now = realNow;
}
if (built) await aFrameWhoseWriteFailsIsAskedOnce();

/**
 * Test K8: in groups of 4, a kept frame past its group's keyframe whose decode fails is decoded again once from its
 * keyframe, both read from the cache, and failing again fails with its decode's reason. Mutant: it is asked of the wire.
 */
async function aKeptFrameInAGroupThatFailsItsDecodeFails() {
  const { w, made, failed } = await keepAheadWorld("keep-group-fails", standInRoot(), { decodeFirst: 8, groupLength: 4, frameCount: 40 });
  while (made[0].decoding.length) made[0].finish();
  for (let i = 8; i < 12; i++) w.onFill(frame(i));
  await tick();
  await onmessage({ data: { kind: "want", indices: [8, 9, 10, 11], decodeFirst: 4 } });
  await tick();
  made[0].finish();
  made[0].fail();
  await tick();
  check(/(^|,)8,9$/.test(made[1]?.decoding.map((m) => m.index).join()) && !failed().length, `9 decoded again after its keyframe on a new decoder (${made[1]?.decoding.map((m) => m.index)})`);
  while (made[1]?.decoding.length && made[1].decoding[0].index !== 9) made[1].finish();
  made[1]?.fail();
  await tick();
  const nine = failed().find((m) => m.index === 9);
  check(!w.asks.includes(9) && nine?.reason === "the stand-in's decode failed", `9 not asked, failed by its decode (asks ${w.asks}, ${nine?.reason})`);
  performance.now = realNow;
  await answerAll(made);
}
if (built) await aKeptFrameInAGroupThatFailsItsDecodeFails();

/**
 * The telemetry: two frames asked together, each served 40 ms after the last, take about 40 ms of wire each, the second
 * timed from the first's last byte, not its own ask; `telemetry` answers the session's counters and the coded bytes in.
 * The frames still owed count down as each lands.
 * Mutants: the wire time from the ask alone; `telemetry` without the session's counters; bytes in not counted; owed answered as 0.
 */
async function theLinkIsAnswered() {
  const w = servedInOrder();
  const connect = globalThis.fakeTransport.connect;
  globalThis.fakeTransport.connect = async () => ({ ...(await connect()), link: async () => ({ rttMs: 12 }) });
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // link`;
  await import("./downloader.js?link");
  await onmessage({ data: { kind: "start", config: { transport, survival: false, decode: false, decoders: 0 } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  posted.length = 0;
  await onmessage({ data: { kind: "want", indices: [0, 1] } });
  const owed = [];
  for (let k = 0; k < 2; k++) {
    await new Promise((r) => setTimeout(r, 40));
    owed.push((await telemetryReply()).arrivals.owed);
    await w.serveOne();
  }
  owed.push((await telemetryReply()).arrivals.owed);
  check(owed.join() === "2,1,0", `telemetry counts the frames asked whose bytes have not come (${owed})`);
  const wire = posted.filter((m) => m.kind === "frame").map((m) => m.stamps.wireMs);
  check(wire.length === 2 && wire.every((ms) => ms >= 35 && ms < 70), `each frame's wire time is about 40 ms (${wire.map(Math.round)})`);
  const link = await telemetryReply();
  check(link?.link?.rttMs === 12 && link.arrivals?.bytes === posted.filter((m) => m.kind === "frame").reduce((s, m) => s + m.wireBytes, 0),
    `telemetry answers the session's counters and the coded bytes in (${JSON.stringify(link)})`);
}
await theLinkIsAnswered();

/**
 * A level series' prefix read from the cache is kept for the session as one from the wire is: frame 0's rest, asked of the
 * wire, reaches its decoder joined to it, whether it lands before the read or after. Mutant: `read` keeps no prefix.
 */
async function aPrefixFromTheCacheJoinsItsRest() {
  for (const restFirst of [true, false]) {
    const root = standInRoot();
    await (await openCache(series, { root: async () => root })).write(0, Uint8Array.from([10, 11]));
    const { w, made } = await cacheWorld(`level-${restFirst}`, root, { perDecoder: 4, askDepth: 1, levels: { frames: 1, level: 1 } });
    await onmessage({ data: { kind: "want", indices: [0, 1] } });
    const rest = { frameIndex: 1, bytes: Uint8Array.from([12, 13]), timing: {} };
    if (restFirst) w.onFill(rest);
    await tick();
    if (!restFirst) w.onFill(rest);
    await tick();
    const sent = made[0].decoding.map((m) => `${m.index}:${[...m.bytes]}`).join(" ");
    check(sent === "0:10,11 1:10,11,12,13" && !w.asks.includes(0), `rest ${restFirst ? "first" : "after"}: the cached prefix, then the rest joined to it (${sent}; asks ${w.asks})`);
    await answerAll(made);
  }
}
if (built) await aPrefixFromTheCacheJoinsItsRest();

// The scroll's backlog: docs/client/evidence/cache-plan.md §11.16.

/** Counts the reads of frame files under the series' directory of `root`. */
async function countReads(root) {
  const dir = await (await root.getDirectoryHandle("coded")).getDirectoryHandle(encodeURIComponent(series.key));
  const reads = [];
  const get = dir.getFileHandle.bind(dir);
  dir.getFileHandle = async (name, o) => (/^\d+$/.test(name) && !o?.create && reads.push(Number(name)), get(name, o));
  return reads;
}

/** Finishes and acknowledges every frame dispatched until none is left: the indices in the order they were decoded. */
async function drain(made, ack) {
  const seen = [];
  for (let n = 0; n < 200; n++) {
    await tick();
    const d = made.find((x) => x.decoding.length);
    if (!d) break;
    const m = d.finish();
    seen.push(m.index);
    await ack(m);
  }
  return seen;
}

const range = (from, to) => Array.from({ length: to - from }, (_, k) => from + k);

/**
 * Test S1: a frame read from the cache for a want the reader has left is not decoded: the next frame decoded is the new
 * want's first, and the new want is decoded whole, none asked of the wire. Mutant: the want's change drops nothing.
 */
async function aFrameTheReaderLeftIsNotDecoded() {
  const { w, made, ack } = await cacheWorld("scroll-left", await storeHolding(range(0, 20)));
  await onmessage({ data: { kind: "want", indices: range(0, 10) } });
  await tick();
  await onmessage({ data: { kind: "want", indices: range(10, 20) } });
  const seen = await drain(made, ack);
  check(seen.join() === `0,${range(10, 20)}`, `frame 0, then the new want 10-19 alone (${seen})`);
  check(w.asks.length === 0 && w.fills.length === 0, `nothing asked (asks ${w.asks}, runs ${JSON.stringify(w.fills)})`);
}
if (built) await aFrameTheReaderLeftIsNotDecoded();

/**
 * Test S1b: a want led by a frame decoded and not yet acknowledged still decodes its kept rest: the frame awaiting its
 * ack takes no decoder's turn, and nothing else wakes the downloader once the decoders are idle. Mutant: a frame
 * awaiting its ack counted as owed by the cache.
 */
async function aFrameAwaitingItsAckLeavesTheRestTheirTurn() {
  const { made, ack } = await cacheWorld("scroll-unacked", await storeHolding(range(0, 3)));
  await onmessage({ data: { kind: "want", indices: [0] } });
  await tick();
  const decoded = made[0].finish();
  await tick();
  await onmessage({ data: { kind: "want", indices: [0, 1, 2] } });
  await tick();
  await ack(decoded);
  const seen = await drain(made, ack);
  check(seen.join() === "1,2", `1 and 2 decoded from the cache though 0 was unacknowledged when they were wanted (${seen})`);
}
if (built) await aFrameAwaitingItsAckLeavesTheRestTheirTurn();

/**
 * Test S2: queued frames still wanted are decoded in the latest want's order, its first D_min at ask priority, ahead of
 * the rest. Mutants: no sort; a queued frame keeps the priority it was read at.
 */
async function theQueueFollowsTheWant() {
  const { made, ack } = await cacheWorld("scroll-order", await storeHolding(range(0, 20)), { perDecoder: 8 });
  await onmessage({ data: { kind: "want", indices: range(0, 20) } });
  await tick();
  const reversed = range(8, 16).reverse();
  await onmessage({ data: { kind: "want", indices: [...reversed, ...range(16, 20)] } });
  const seen = await drain(made, ack);
  check(seen.join() === `${range(0, 8)},${reversed},${range(16, 20)}`, `0-7 were with the decoder, 8-15 queued, then the reversed want's order (${seen})`);
}
if (built) await theQueueFollowsTheWant();

/** Test S2b: a frame read at ask priority that a later want ranks past D_min falls behind one it ranks first. Mutant: a queued frame keeps its read's priority. */
async function aQueuedFrameTakesItsNewPlace() {
  const { made, ack } = await cacheWorld("scroll-place", await storeHolding(range(0, 20)), { perDecoder: 8 });
  await onmessage({ data: { kind: "want", indices: range(0, 20) } });
  await tick();
  await onmessage({ data: { kind: "want", indices: [...range(16, 20), ...range(8, 16)] } });
  await tick();
  await onmessage({ data: { kind: "want", indices: [...range(8, 12), ...range(16, 20), ...range(12, 16)] } });
  const seen = await drain(made, ack);
  check(seen.join() === `${range(0, 12)},${range(16, 20)},${range(12, 16)}`, `0-7, then 8-11 ahead of 16-19, read earlier at ask priority (${seen})`);
}
if (built) await aQueuedFrameTakesItsNewPlace();

/** Test S3: a want of 20 kept frames reads no more than the decoders take: one decoding, one queued. Mutant: no bound. */
async function theCacheIsReadAsTheDecodersFree() {
  const root = await storeHolding(range(0, 20));
  const reads = await countReads(root);
  const { made, ack } = await cacheWorld("scroll-reads", root);
  await onmessage({ data: { kind: "want", indices: range(0, 20) } });
  await tick();
  check(reads.length <= 2, `at most 2 frames read before a decode ends (${reads})`);
  const seen = await drain(made, ack);
  check(seen.join() === range(0, 20).join() && reads.length === 20, `then each read once and decoded in order (${seen}; reads ${reads})`);
}
if (built) await theCacheIsReadAsTheDecodersFree();

/**
 * Test S4: at G = 8, a want that leaves a group mid-way lets its decoder finish the group, nothing fails, and a want back
 * into it decodes it from its keyframe. Mutant: a begun group's queued frames dropped.
 */
async function aGroupLeftMidWayIsDecodedFromItsKeyframe() {
  const { made, ack, failed } = await cacheWorld("scroll-group", await storeHolding(range(0, 32)), { groupLength: 8, frameCount: 32, perDecoder: 2 });
  await onmessage({ data: { kind: "want", indices: range(0, 8) } });
  await tick();
  await onmessage({ data: { kind: "want", indices: range(16, 24) } });
  const left = await drain(made, ack);
  await onmessage({ data: { kind: "want", indices: range(3, 8) } });
  const back = await drain(made, ack);
  check(left.join() === `${range(0, 8)},${range(16, 24)}`, `the begun group to its end, then the new group (${left})`);
  check(back.join() === range(0, 8).join(), `back into the group: from its keyframe (${back})`);
  check(failed().length === 0, `nothing failed (${failed().map((m) => `${m.index}: ${m.reason}`)})`);
}
if (built) await aGroupLeftMidWayIsDecodedFromItsKeyframe();

/**
 * Test S7: at G = 8, a queued keyframe the want no longer names, its group's next frame wanted, is kept for it: 17 does
 * not fail for want of 16. Mutant: no check of the group's later frames before a drop.
 */
async function aKeyframeAWantedFrameNeedsIsKept() {
  const { made, ack, failed } = await cacheWorld("scroll-key", await storeHolding(range(0, 32)), { groupLength: 8, frameCount: 32 });
  await onmessage({ data: { kind: "want", indices: range(0, 8) } });
  await tick();
  await onmessage({ data: { kind: "want", indices: range(16, 24) } });
  await tick();
  await onmessage({ data: { kind: "want", indices: range(17, 24) } });
  const seen = await drain(made, ack);
  check(seen.join() === `${range(0, 8)},${range(16, 24)}`, `the begun group 0-7, then 16-23 (${seen})`);
  check(failed().length === 0, `nothing failed (${failed().map((m) => `${m.index}: ${m.reason}`)})`);
}
if (built) await aKeyframeAWantedFrameNeedsIsKept();

/**
 * Test S8: a queued frame still wanted but past what the decoders take leaves the queue and is decoded in its turn; a
 * frame asked by itself stays, whatever the want. Mutants: a dropped frame no longer owed; an ask leaves it droppable.
 */
async function aFrameStillWantedIsDecodedInItsTurn() {
  const { made, ack } = await cacheWorld("scroll-turn", await storeHolding(range(0, 20)));
  await onmessage({ data: { kind: "want", indices: range(0, 20) } });
  await tick();
  await onmessage({ data: { kind: "want", indices: [...range(10, 20), ...range(0, 10)] } });
  const seen = await drain(made, ack);
  check(seen.join() === `0,${range(10, 20)},${range(1, 10)}`, `0, then 10-19, then 1-9 (${seen})`);
  const asked = await cacheWorld("scroll-asked", await storeHolding(range(0, 20)));
  await onmessage({ data: { kind: "want", indices: range(0, 4) } });
  await tick();
  await onmessage({ data: { kind: "ask", index: 1 } });
  await onmessage({ data: { kind: "want", indices: range(10, 14) } });
  const then = await drain(asked.made, asked.ack);
  check(then.includes(1), `frame 1, asked, is decoded (${then})`);
}
if (built) await aFrameStillWantedIsDecodedInItsTurn();

/**
 * Test S9: a read that lands after the reader left its frame is not decoded; one the want still holds further down is
 * decoded in its turn. Mutants: a frame in hand dispatched before the want is served; a dropped frame no longer owed.
 */
async function aReadLandingAfterTheReaderLeftIsNotDecoded() {
  const { made, ack } = await cacheWorld("scroll-late-read", await storeHolding(range(0, 20)));
  await onmessage({ data: { kind: "want", indices: range(0, 10) } });
  await onmessage({ data: { kind: "want", indices: range(10, 20) } });
  const seen = await drain(made, ack);
  check(seen.join() === range(10, 20).join(), `10-19 alone (${seen})`);
  const still = await cacheWorld("scroll-late-read-wanted", await storeHolding(range(0, 20)));
  await onmessage({ data: { kind: "want", indices: range(0, 20) } });
  await onmessage({ data: { kind: "want", indices: [...range(10, 20), ...range(0, 10)] } });
  const then = await drain(still.made, still.ack);
  check(then.join() === `${range(10, 20)},${range(0, 10)}`, `10-19, then 0-9 still wanted (${then})`);
}
if (built) await aReadLandingAfterTheReaderLeftIsNotDecoded();

/** Test S5: a frame from the wire the want has left is still decoded, never asked again: its bytes are nowhere else. Mutant: wire frames dropped too. */
async function aFrameFromTheWireIsKept() {
  const { w, made, ack } = await cacheWorld("scroll-wire", standInRoot());
  await onmessage({ data: { kind: "want", indices: range(0, 4) } });
  await tick();
  for (const i of range(0, 4)) w.owed.shift()?.() ?? w.onFill?.(frame(i));
  await tick();
  await onmessage({ data: { kind: "want", indices: range(10, 14) } });
  const seen = await drain(made, ack);
  check(range(0, 4).every((i) => seen.includes(i)), `0-3 decoded (${seen})`);
  check(w.asks.filter((i) => i < 4).length === new Set(w.asks.filter((i) => i < 4)).size, `none asked twice (${w.asks})`);
}
if (built) await aFrameFromTheWireIsKept();

/**
 * Test S10: at G = 1, kept frames fill idle decoders while the want's head is still on the wire: frames the wire owes do
 * not count against the read bound. Want 0-19, 10-19 kept, the wire silent. Mutant: wire frames counted (review B1).
 */
async function keptFramesDecodeWhileTheHeadIsOnTheWire() {
  const { made, dispatched } = await cacheWorld("scroll-half", await storeHolding(range(10, 20)), { decoders: 3, perDecoder: 2 });
  await onmessage({ data: { kind: "want", indices: range(0, 20) } });
  await tick();
  check(dispatched().sort((a, b) => a - b).join() === range(10, 16).join(), `kept 10-15 with the decoders while 0-9 are owed (${dispatched()})`);
  await answerAll(made);
}
if (built) await keptFramesDecodeWhileTheHeadIsOnTheWire();

const { Session } = await import("node:inspector/promises");

/** Calls of each function named `name` in the downloader loaded with `tag` in its URL while `run` runs, by V8's precise coverage. */
async function callsOf(name, tag, run) {
  const s = new Session();
  s.connect();
  await s.post("Profiler.enable");
  await s.post("Profiler.startPreciseCoverage", { callCount: true, detailed: true });
  await run();
  const { result } = await s.post("Profiler.takePreciseCoverage");
  await s.post("Profiler.stopPreciseCoverage");
  s.disconnect();
  const fns = result.filter((r) => r.url.includes(tag)).flatMap((r) => r.functions);
  return fns.filter((f) => f.functionName === name).reduce((n, f) => n + f.ranges[0].count, 0);
}

/** Lands each frame of `indices` in turn: its ask if one is owed, else on the run. */
const land = (w, indices) => { for (const i of indices) w.owed.shift()?.() ?? w.onFill?.(frame(i)); };

/**
 * Test S11: with nothing of the want kept, a cold fill of 200 frames looks through the want's frames for kept ones once
 * for its want, not once for every frame landed or decoded. Mutant: `serveKept` looks on every call (the parent).
 */
async function aColdFillLooksForKeptFramesOnce() {
  let seen = [];
  const looks = await callsOf("owed", "cache-cold-looks", async () => {
    const { w, made, ack } = await cacheWorld("cold-looks", standInRoot());
    await onmessage({ data: { kind: "want", indices: range(0, 200) } });
    await tick();
    land(w, range(0, 200));
    seen = await drain(made, ack);
  });
  check(seen.join() === range(0, 200).join(), `the 200 frames decoded in order (${seen.length})`);
  check(looks <= 200, `at most one look at each frame of the want (${looks})`);
}
if (built) await aColdFillLooksForKeptFramesOnce();

/**
 * Test S12: cold, frames that land out of the want's order and a want that reverses what is queued are both decoded in
 * the want's order. Mutants: a landed frame pushed at its queue's end; no pass when the want changes.
 */
async function aColdQueueFollowsTheWant() {
  const landed = await cacheWorld("cold-landed", standInRoot());
  await onmessage({ data: { kind: "want", indices: range(0, 4) } });
  await tick();
  for (const i of [3, 2, 1, 0]) landed.w.onFill(frame(i));
  await tick();
  const first = await drain(landed.made, landed.ack);
  check(first.join() === "3,0,1,2", `the first to land, then the rest in the want's order (${first})`);
  const jumped = await cacheWorld("cold-jump", standInRoot());
  await onmessage({ data: { kind: "want", indices: range(0, 10) } });
  await tick();
  land(jumped.w, range(0, 10));
  await tick();
  await onmessage({ data: { kind: "want", indices: range(0, 10).reverse() } });
  const then = await drain(jumped.made, jumped.ack);
  check(then.join() === `0,${range(1, 10).reverse()}`, `0 with the decoder, then the reversed want (${then})`);
}
if (built) await aColdQueueFollowsTheWant();

/** Test S13: a reopen that jumps reads the kept frames in the same order as before passes ran only on need. Mutant: no pass when the want changes. */
async function aReopenAndAJumpReadInTheirOrder() {
  const root = await storeHolding(range(0, 30));
  const reads = await countReads(root);
  const { made, ack } = await cacheWorld("reopen-jump", root, { decoders: 2, perDecoder: 2 });
  await onmessage({ data: { kind: "want", indices: range(0, 30) } });
  await tick();
  for (let k = 0; k < 3; k++) await ack(made.find((d) => d.decoding.length).finish());
  await onmessage({ data: { kind: "want", indices: range(15, 30).reverse() } });
  const seen = await drain(made, ack);
  check(reads.join() === `${range(0, 11)},${range(15, 30).reverse()}`, `0-10 read for the first want, then the jump's in its order (${reads})`);
  // The stand-in's drain finishes the first decoder's frames first: 1 and 3 wait on the second.
  check(seen.join() === `5,6,${range(15, 30).reverse()},1,3`, `the jump's frames in its order (${seen})`);
}
if (built) await aReopenAndAJumpReadInTheirOrder();

/**
 * Test S14: with no kept frame left unread, frames read for the want still leave the queue when frames landing from the
 * wire take their place in what the decoders take, and are read again in their turn. Mutant: a frame read for the want
 * not counted as kept for it.
 */
async function aReadFramePushedPastTheBoundLeavesTheQueue() {
  const root = await storeHolding(range(5, 9));
  const reads = await countReads(root);
  const { w, made, ack } = await cacheWorld("bound-after-reads", root, { perDecoder: 2 });
  await onmessage({ data: { kind: "want", indices: range(0, 10) } });
  await tick();
  land(w, [0, 1]);
  const seen = await drain(made, ack);
  check(reads.join() === "5,6,7,8,7,8", `7 and 8 read again in their turn (${reads})`);
}
if (built) await aReadFramePushedPastTheBoundLeavesTheQueue();

/**
 * A kept copy waits for the downloader to fall quiet, and reaches the disk once it has, however it got there: a run whose
 * stream ends short after its one decoded frame leaves nothing owed, and frame 0 is still written.
 */
async function aWriteIsWokenByAFailedRun() {
  const root = standInRoot();
  const { w, made, ack, failed } = await cacheWorld("quiet-by-failure", root);
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  w.onFill(frame(0));
  await tick();
  await ack(made[0].finish());
  w.onFillError(1, "truncated: 2 of 4 bytes");
  await tick(20);
  const after = await openCache(series, { root: async () => root });
  check(after.has(0), `frame 0 reaches the disk once nothing is owed (on disk ${after.has(0)}; failed ${failed().map((m) => m.index)})`);
}
if (built) await aWriteIsWokenByAFailedRun();

/**
 * Test S15: a reopen of 200 kept frames looks at no more than ten frames of the want for each frame it
 * decodes, not at the whole want on every frame read or decoded. Mutant: the pass filters the whole decode order (the parent).
 */
async function aReopenLooksOnlyAtTheNextFrames() {
  let seen = [];
  const root = await storeHolding(range(0, 200));
  const looks = await callsOf("owed", "cache-reopen-looks", async () => {
    const { made, ack } = await cacheWorld("reopen-looks", root);
    await onmessage({ data: { kind: "want", indices: range(0, 200) } });
    seen = await drain(made, ack);
  });
  check(seen.join() === range(0, 200).join(), `the 200 frames decoded in order (${seen.length})`);
  check(looks <= 2_000, `at most ten looks a frame, not the parent's 120 200 (${looks})`);
}
if (built) await aReopenLooksOnlyAtTheNextFrames();

/**
 * Test S16: frames read for the want and pushed out of the queue by frames landing from the wire, none read for it left,
 * are still read in their turn. Mutant: a kept, unread frame of the want not counted as kept for it.
 */
async function keptFramesPushedOutAreStillRead() {
  const { w, made, ack } = await cacheWorld("pushed-out-read", await storeHolding(range(5, 10)));
  await onmessage({ data: { kind: "want", indices: range(0, 11) } });
  land(w, [0]);
  await tick();
  land(w, [1]);
  await tick();
  const seen = [];
  for (const i of [2, 3, 4, 10]) {
    seen.push(...(await drain(made, ack)));
    land(w, [i]);
    await tick();
  }
  seen.push(...(await drain(made, ack)));
  check(seen.slice().sort((a, b) => a - b).join() === range(0, 11).join(), `all 11 frames decoded, 5-9 read (${seen})`);
}
if (built) await keptFramesPushedOutAreStillRead();

/**
 * A frame asked of the wire again after its decoder was lost, the session having closed while idle and its re-dial
 * failing, is a lost ask: failed as `lost`, so the view wants it again, as every other frame whose dial failed
 * (docs/client/design.md §Decided), not withheld for the session.
 */
async function aLostDecodeWhoseRedialFailsIsLost() {
  let closed = null;
  let dials = 0;
  const fed = { fill: null };
  globalThis.fakeTransport = {
    connect: async () => {
      if (++dials > 1) throw new Error("the network is gone");
      return {
        requestFrame: () => new Promise(() => {}),
        stats: () => ({ closed, lastByteAt: performance.now() }),
        fillFrames: (from, to, onFrame) => (fed.fill = onFrame),
        endStream: async () => {},
        releaseWireBuffer() {},
        close() {},
      };
    },
  };
  const made = handDecoders();
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // lost-decode-redial-fails`;
  await import("./downloader.js?lost-decode-redial-fails");
  await onmessage({ data: { kind: "start", config: { decoders: 1, perDecoder: 2, transport, decoderWorker: "x" } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await onmessage({ data: { kind: "want", indices: [0, 1, 2, 3] } });
  fed.fill(frame(0));
  await settle();
  closed = "session closed (code 0)";
  posted.length = 0;
  made[0].crash();
  for (let k = 0; k < 5; k++) await settle();
  const zero = posted.find((m) => m.kind === "failed" && m.index === 0);
  check(zero?.lost === true, `frame 0, its re-dial failed, is failed as lost (${JSON.stringify(zero)})`);
  const ends = posted.filter((m) => m.kind === "ended");
  check(JSON.stringify(ends) === '[{"kind":"ended","cause":"closed","code":0}]', `the page hears the close's code (${JSON.stringify(ends)})`);
}
await aLostDecodeWhoseRedialFailsIsLost();


/** A downloader on a fake transport whose dials `answer(n)` makes, with a network that fires `change` (to a new type if given), and a worker scope `online` and `offline`, on demand. */
async function changeWorld(name, config, answer, type, firstUrl = "https://x.invalid/") {
  const network = Object.assign(new EventTarget(), { type });
  const scope = new EventTarget();
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection: network }, configurable: true });
  const w = { dials: [], dialledAt: [], wsUrls: [], closedAt: [], deadlines: [] };
  globalThis.fakeTransport = {
    connect: async (url, _certHash, options) => {
      w.wsUrls.push(options.wsUrl);
      w.deadlines.push(options.dialMs);
      w.dialledAt.push(performance.now());
      const n = w.dials.push(url);
      const s = await answer(n, url);
      return { ...s, close: () => w.closedAt.push([n, w.dials.length]) };
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
  posted.length = 0;
  const quietScope = globalThis.addEventListener;
  globalThis.addEventListener = scope.addEventListener.bind(scope);
  await import(`./downloader.js?${name}`);
  globalThis.addEventListener = quietScope;
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 1 }, ...config } } });
  await onmessage({ data: { kind: "dial", url: firstUrl, certHash: "ab" } });
  w.change = (to = network.type) => {
    network.type = to;
    network.dispatchEvent(new Event("change"));
  };
  w.fire = (type) => scope.dispatchEvent(new Event(type));
  return w;
}

const alive = (frames) => ({
  requestFrame: (i) => (frames ? Promise.resolve({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }) : new Promise(() => {})),
  stats: () => ({ closed: null, lastByteAt: performance.now() }),
  fillFrames() {},
  endStream: async () => {},
});

/** A session the web view keeps open after its network went: at a `change` to cellular the page dials within 50 ms, and the
 *  owed ask lands on the new session, long before the stall. Mutants: the dial on a new type dropped; a dial only once the session closed. */
async function aChangeToANetworkDialsWhileTheSessionIsOpen() {
  const w = await changeWorld("change-redial", {}, async (n) => alive(n > 1), "wifi");
  await onmessage({ data: { kind: "ask", index: 0 } });
  const changedAt = performance.now();
  w.change("cellular");
  for (let n = 0; n < 50 && w.dials.length < 2; n++) await waitMs(5);
  const after = w.dialledAt[1] - changedAt;
  check(w.dials.length === 2 && after < 50, `the change to cellular dials ${after.toFixed(0)} ms after it, under 50 (${w.dials.length} dials)`);
  await landed(0);
  check(posted.some((m) => m.kind === "frame" && m.index === 0) && w.closedAt.join() === "1,1", `the owed ask lands on the new session, the kept one closed (${JSON.stringify(w.closedAt)})`);
}

const landed = async (index) => {
  for (let n = 0; n < 50 && !posted.some((m) => m.kind === "frame" && m.index === index); n++) await new Promise((r) => setTimeout(r, 10));
};

const waitMs = (ms) => new Promise((r) => setTimeout(r, ms));
await aChangeToANetworkDialsWhileTheSessionIsOpen();

/** A change while nothing is owed (between paced asks) still dials at once, and the next ask rides the new session without a dial of its own, on WebTransport. Mutants: resume returns when nothing is owed; the `!idle` guard on the move to the WebSocket dropped. */
async function aChangeDialsWhenNothingIsOwed() {
  const fallback = "data:text/javascript,export const TransportSession = globalThis.fakeTransport; // change-redial-idle's WebSocket";
  const w = await changeWorld("change-redial-idle", { fallback }, async () => alive(true), "wifi");
  await onmessage({ data: { kind: "ask", index: 0 } });
  await landed(0);
  w.change("cellular");
  for (let n = 0; n < 50 && w.dials.length < 2; n++) await new Promise((r) => setTimeout(r, 10));
  check(w.dials.length === 2 && w.closedAt.join() === "1,1", `an idle change closes the session and dials at once (${w.dials.length} dials, closed ${JSON.stringify(w.closedAt)})`);
  await onmessage({ data: { kind: "ask", index: 1 } });
  await landed(1);
  check(w.dials.length === 2 && posted.some((m) => m.kind === "frame" && m.index === 1), `the next ask lands on the session the change dialled (${w.dials.length} dials)`);
  check(!posted.some((m) => m.kind === "carrier" && m.overWebSocket), "an idle change keeps the page off the WebSocket");
  check(!posted.some((m) => m.kind === "ended"), "a re-dial the page's own change asked for is no end the page hears: it heard the change");
}
await aChangeDialsWhenNothingIsOwed();

/** Each of seven changes of network with no frame between dials once: a successful idle dial gives the re-dial budget back. Mutant: the budget left spent (the sixth change closes the session and dials nothing). */
async function everyIdleChangeDials() {
  const w = await changeWorld("change-redial-every", {}, async () => alive(true), "wifi");
  await onmessage({ data: { kind: "ask", index: 0 } });
  await landed(0);
  const seen = [];
  for (let k = 0; k < 7; k++) {
    w.change(k % 2 ? "wifi" : "cellular");
    await waitMs(60);
    seen.push(w.dials.length);
  }
  check(seen.join() === "2,3,4,5,6,7,8", `seven idle changes, seven dials (dials after each ${seen})`);
  await onmessage({ data: { kind: "ask", index: 1 } });
  await landed(1);
  check(w.dials.length === 8 && posted.some((m) => m.kind === "frame" && m.index === 1), `the next ask lands on the last session dialled (${w.dials.length} dials)`);
}
await everyIdleChangeDials();

/** An idle change on a network that refuses every dial stops after the budget's tries, and a later change dials nothing. Mutant: a failed idle dial gives the budget back too. */
async function aRunOfFailedIdleDialsEnds() {
  const w = await changeWorld("change-redial-dead", {}, async (n) => {
    if (n > 1) throw new Error("refused");
    return alive(true);
  }, "wifi");
  await onmessage({ data: { kind: "ask", index: 0 } });
  await landed(0);
  w.change("cellular");
  await waitMs(200);
  const tried = w.dials.length;
  w.change("wifi");
  await waitMs(100);
  check(tried === 7 && w.dials.length === 7, `one session and six refused re-dials, then nothing (${tried}, then ${w.dials.length} dials)`);
}
await aRunOfFailedIdleDialsEnds();

/** Sessions that open and die before a frame are dialled again `redialMs` apart, not in a
 *  loop, and the ask stays owed. Mutant: the wait only after a dial that failed. */
async function sessionsDyingBeforeAFrameAreDialledApart() {
  const timedOut = (i) => waitMs(5).then(() => Promise.reject(Object.assign(new Error(`timeout waiting for frame ${i}`), { name: "FrameTimeoutError" })));
  const w = await changeWorld("redial-dying", { survival: { stallMs: 60_000, redialMs: 40 } }, async () => ({ ...alive(false), requestFrame: timedOut }), "wifi");
  await onmessage({ data: { kind: "ask", index: 0 } });
  await waitMs(400);
  const failure = posted.find((m) => m.kind === "failed" && m.index === 0);
  check(!failure && w.dials.length >= 5 && w.dials.length <= 12, `400 ms of sessions dying, dials 40 ms apart, the ask not failed (${w.dials.length} dials, ${failure?.reason})`);
  await onmessage({ data: { kind: "close" } });
}
await sessionsDyingBeforeAFrameAreDialledApart();

/** A frame arriving ends the spacing: a session that delivered and then died is dialled again at once. Mutant: the spacing kept across a frame. */
async function aFrameEndsTheSpacing() {
  const timedOut = (i) => waitMs(5).then(() => Promise.reject(Object.assign(new Error(`timeout waiting for frame ${i}`), { name: "FrameTimeoutError" })));
  const at = [];
  const w = await changeWorld("redial-after-a-frame", { survival: { stallMs: 60_000, redialMs: 300 } }, async (n) => {
    at.push(performance.now());
    return { ...alive(true), requestFrame: (i) => (n === 2 && i === 0 ? Promise.resolve({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }) : timedOut(i)) };
  });
  await onmessage({ data: { kind: "ask", index: 0 } });
  await landed(0);
  await onmessage({ data: { kind: "ask", index: 1 } });
  await waitMs(100);
  check(w.dials.length >= 3 && at[2] - at[1] < 100, `after a frame, the re-dial is at once, not 300 ms after the last (${w.dials.length} dials, ${(at[2] - at[1]).toFixed(0)} ms)`);
  await onmessage({ data: { kind: "close" } });
}
await aFrameEndsTheSpacing();

/** `online` on a new type dials as `change` does; `offline` only watches. Mutants: `online` back to watch; `offline` given the dial. */
async function onlineDialsAndOfflineDoesNot() {
  const w = await changeWorld("online-offline", {}, async () => alive(true), "wifi");
  await onmessage({ data: { kind: "ask", index: 0 } });
  await landed(0);
  w.fire("offline");
  await new Promise((r) => setTimeout(r, 50));
  check(w.dials.length === 1, `offline dials nothing (${w.dials.length} dials)`);
  navigator.connection.type = "cellular";
  w.fire("online");
  for (let n = 0; n < 50 && w.dials.length < 2; n++) await new Promise((r) => setTimeout(r, 10));
  check(w.dials.length === 2, `online re-dials as a change does (${w.dials.length} dials)`);
}
await onlineDialsAndOfflineDoesNot();

/** Where the type is unknown (desktop Chromium), a `change` is mostly a new estimate: it dials nothing, and the stall stays the answer. Mutant: an unknown type counted as a new network. */
async function anUnknownTypesChangeDialsNothing() {
  const w = await changeWorld("change-off", {}, async () => alive(false));
  await onmessage({ data: { kind: "ask", index: 0 } });
  w.change();
  w.fire("online");
  await new Promise((r) => setTimeout(r, 50));
  check(w.dials.length === 1 && w.closedAt.length === 0, `no dial on an unknown type's change or online (${w.dials.length} dials)`);
}
await anUnknownTypesChangeDialsNothing();

const pause = () => new Promise((r) => setTimeout(r, 30));

/** Only a move of the connection's type to a network dials: not a new estimate (the same type), not `none`, not an `online` that brings no new type. Mutants: every event acts; `none` counted as a network. */
async function onlyANewNetworkRedials() {
  const w = await changeWorld("change-type", {}, async () => alive(true), "wifi");
  w.change();
  await pause();
  check(w.dials.length === 1, `a change that keeps the type dials nothing (${w.dials.length} dials)`);
  w.change("none");
  w.fire("online");
  await pause();
  check(w.dials.length === 1, `a change to none, and online with it, dial nothing (${w.dials.length} dials)`);
  w.change("cellular");
  await pause();
  w.fire("online");
  await pause();
  check(w.dials.length === 2, `the change to a new network dials once, its online nothing more (${w.dials.length} dials)`);
}
await onlyANewNetworkRedials();

/** After a refused dial, first or re-dial, a `change` that reaches a network ends the wait: the next dial follows it, not
 *  `redialMs` after the refusal; a `change` to `none` wakes nothing. Mutants: the wake dropped; `none` counted as a network. */
async function aNetworksArrivalEndsTheWaitAfterARefusedDial() {
  for (const refused of ["first", "re-dial"]) {
    const at = [];
    const turn = (type, ms) => setTimeout(() => {
      navigator.connection.type = type;
      at.push([type, performance.now()]);
      navigator.connection.dispatchEvent(new Event("change"));
    }, ms);
    const closing = () => {
      const s = { closed: null };
      return { ...alive(true), requestFrame: () => ((s.closed = "the path went"), Promise.reject(new Error("session closed"))), stats: () => ({ closed: s.closed, lastByteAt: 0 }) };
    };
    const refusedAt = refused === "first" ? 1 : 2;
    const dialledAt = [];
    const w = await changeWorld(`network-arrival-${refused}`, { survival: { stallMs: 60_000, redialMs: 2000, tries: 5 } }, async (n) => {
      dialledAt.push(performance.now());
      if (n === refusedAt) {
        turn("none", 20);
        turn("cellular", 100);
        throw new Error("no network");
      }
      return n < refusedAt ? closing() : alive(true);
    }, "wifi");
    await onmessage({ data: { kind: "ask", index: 0 } });
    for (let n = 0; n < 100 && !posted.some((m) => m.kind === "frame"); n++) await new Promise((r) => setTimeout(r, 10));
    const cellularAt = at.find(([type]) => type === "cellular")?.[1];
    const next = dialledAt[refusedAt] - cellularAt;
    check(w.dials.length === refusedAt + 1 && posted.some((m) => m.kind === "frame"), `${refused}: the dial after the refusal serves the ask (${w.dials.length} dials)`);
    check(next >= 0 && next < 50, `${refused}: the next dial follows the change to cellular by ${next.toFixed(0)} ms, under 50, not 2000 ms after the refusal`);
  }
}
await aNetworksArrivalEndsTheWaitAfterARefusedDial();

/** A session lost to a timed-out ask, then re-dials as `answer` says, with a transport file that names `fresh`: the URLs dialled and the reads. */
async function transportFileWorld(name, config, answer, read = async () => new Response(JSON.stringify({ wt_url: "https://fresh.invalid/", cert_sha256: "cd" })), firstUrl = undefined) {
  let reads = 0;
  globalThis.fetch = () => {
    reads++;
    return read();
  };
  const w = await changeWorld(name, { transportFile: "https://x.invalid/wt/dev-transport.json", ...config }, async (n) => {
    if (n === 1) return { ...alive(false), requestFrame: (i) => Promise.reject(Object.assign(new Error(`timeout waiting for frame ${i}`), { name: "FrameTimeoutError" })) };
    return answer(n);
  }, undefined, firstUrl);
  await onmessage({ data: { kind: "ask", index: 0 } });
  for (let n = 0; n < 50 && !posted.some((m) => m.kind === "frame"); n++) await new Promise((r) => setTimeout(r, 10));
  return { dials: w.dials, wsUrls: w.wsUrls, reads: () => reads };
}

/** With `transportFileOnFailure`, a re-dial uses the pair in hand and reads the transport file only after a dial fails; without it, before each re-dial. Mutant: the read before each re-dial kept. */
async function theTransportFileIsReadAfterAFailedDial() {
  const ok = await transportFileWorld("file-in-hand", { transportFileOnFailure: true }, async () => alive(true));
  check(ok.reads() === 0 && ok.dials[1] === "https://x.invalid/", `a re-dial that works reads nothing (${ok.reads()} reads, ${ok.dials})`);
  // The read lands inside the wait before the next dial, a turn that a 1 ms `redialMs` gives a loaded machine none of.
  const refused = await transportFileWorld("file-refused", { transportFileOnFailure: true, survival: { stallMs: 60_000, redialMs: 100 } }, async (n) => {
    if (n === 2) throw new Error("refused");
    return alive(true);
  });
  check(refused.reads() === 1 && refused.dials.join() === "https://x.invalid/,https://x.invalid/,https://fresh.invalid/", `a refused re-dial reads once and dials the new pair (${refused.reads()} reads, ${refused.dials})`);
  const before = await transportFileWorld("file-before", {}, async () => alive(true));
  check(before.reads() === 1 && before.dials[1] === "https://fresh.invalid/", `without it the file is read before the re-dial (${before.reads()} reads)`);
}
await theTransportFileIsReadAfterAFailedDial();

/** With `transportFileOnFailure`, a read that hangs on the dead path does not hold the next re-dial, which takes the pair in hand. Mutant: the read awaited before the failure is thrown. */
async function aHungReadHoldsNoRedial() {
  const w = await transportFileWorld("file-hung", { transportFileOnFailure: true }, async (n) => {
    if (n === 2) throw new Error("no network");
    return alive(true);
  }, () => new Promise(() => {}));
  check(w.reads() === 1 && w.dials.join() === "https://x.invalid/,https://x.invalid/,https://x.invalid/" && posted.some((m) => m.kind === "frame"), `the next re-dial went ahead of the hung read (${w.reads()} reads, ${w.dials})`);
}
await aHungReadHoldsNoRedial();

/** IndexedDB as far as the downloader's memory of failed hosts uses it, the hosts in `idb`. */
const idb = new Map();
const done = (f) => {
  const r = {};
  setTimeout(() => ((r.result = f()), r.onsuccess?.()));
  return r;
};
globalThis.indexedDB = {
  open: () => done(() => ({
    createObjectStore() {},
    transaction: () => ({ objectStore: () => ({
      getAllKeys: () => done(() => [...idb.keys()]),
      getAll: () => done(() => [...idb.values()]),
      put: (at, host) => done(() => idb.set(host, at)),
      delete: (host) => done(() => idb.delete(host)),
    }) }),
  })),
};

/** A page with a WebTransport carrier and the WebSocket one, each answering its nth dial with `quic(n)` and `tcp(n)`; asks frame 0. */
async function carriersWorld(name, quic, tcp, survival = { stallMs: 60_000, redialMs: 1, tries: 2 }, config = {}) {
  const w = { dials: [] };
  // A session that serves nothing also sends nothing: the stall watch finds it silent.
  const session = (frames) => typeof frames === "object" ? frames : { ...alive(frames), close() {}, ...(!frames && { stats: () => ({ closed: null, lastByteAt: 0 }) }) };
  globalThis.fakeQuic = { connect: async () => (w.dials.push("quic"), session(await quic(w.dials.filter((d) => d === "quic").length))) };
  globalThis.fakeTcp = { connect: async () => (w.dials.push("tcp"), session(await tcp(w.dials.filter((d) => d === "tcp").length))) };
  const of = (g) => `data:text/javascript,export const TransportSession = globalThis.${g}; // ${name}`;
  posted.length = 0;
  await import(`./downloader.js?${name}`);
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport: of("fakeQuic"), fallback: of("fakeTcp"), survival, ...config } } });
  await onmessage({ data: { kind: "dial", url: "https://pacs.invalid:4433/", certHash: "ab" } });
  await onmessage({ data: { kind: "ask", index: 0 } });
  for (let n = 0; n < 500 && !posted.some((m) => m.kind === "frame" || m.kind === "failed"); n++) await new Promise((r) => setTimeout(r, 10));
  await new Promise((r) => setTimeout(r, 20));
  return w;
}
const unreached = () => Promise.reject(Object.assign(new Error("WebTransport handshake timed out"), { unreached: true }));

/** A WebTransport dial that never reached the server goes to the WebSocket, which serves the page, and the host is remembered for a day while a WebTransport probe beside it is unreached too. Mutant: the `unreached` test dropped from the fallback's condition, and the remember call removed. */
async function anUnreachedDialGoesToTheWebSocket() {
  idb.clear();
  const w = await carriersWorld("fallback", unreached, async () => true);
  check(w.dials.join() === "quic,tcp,quic" && posted.some((m) => m.kind === "frame" && m.index === 0), `an unreached dial is followed by the WebSocket, which serves, and one probe (${w.dials})`);
  check(posted.some((m) => m.kind === "carrier" && m.overWebSocket === true), "the consumer hears the page is on the WebSocket");
  check(Date.now() - (idb.get("pacs.invalid") ?? 0) < 1000, `the host is remembered (${[...idb.keys()]})`);
}
await anUnreachedDialGoesToTheWebSocket();

/** A network down as the page opens: WebTransport unreached, the WebSocket up once it is back, and the probe beside it reaching the server. The page stays on the WebSocket; the host is forgotten, the probe's session closed. Mutants: the probe not run on a fallback; its session left open. */
async function aBlipAtOpenIsNotRemembered() {
  idb.clear();
  let closed = 0;
  const w = await carriersWorld("blip", (n) => (n === 1 ? unreached() : Promise.resolve({ close: () => closed++ })), async () => true);
  check(w.dials.join() === "quic,tcp,quic" && posted.some((m) => m.kind === "frame") && idb.size === 0, `a blip at open: ${w.dials}, ${idb.size} remembered`);
  check(closed === 1, `the probe's session is closed (${closed})`);
  check(posted.findLast((m) => m.kind === "carrier")?.overWebSocket === true, "the page stays on the WebSocket");
}
await aBlipAtOpenIsNotRemembered();

/**
 * IndexedDB refused, as a private window may: no host is remembered, so the page dials WebTransport first, and an
 * unreached dial still reaches the WebSocket, which serves. Mutant: `requested`'s `onerror` removed.
 */
async function aRefusedIndexedDbDialsWebTransportFirst() {
  const kept = globalThis.indexedDB;
  const refused = () => {
    const r = {};
    setTimeout(() => ((r.error = new DOMException("the stand-in refused", "InvalidStateError")), r.onerror?.()));
    return r;
  };
  globalThis.indexedDB = { open: refused };
  const hung = new Promise((r) => setTimeout(() => r({ dials: ["none: the dial waits on the refused read"] }), 3000).unref());
  const w = await Promise.race([carriersWorld("idb-refused", unreached, async () => true), hung]);
  globalThis.indexedDB = kept;
  check(w.dials[0] === "quic" && w.dials[1] === "tcp" && posted.some((m) => m.kind === "frame" && m.index === 0), `WebTransport first, then the WebSocket, which serves (${w.dials})`);
}
await aRefusedIndexedDbDialsWebTransportFirst();

/** A series refused behind WebTransport's `ready` is not a failed dial: no WebSocket, nothing remembered. Mutant: any WebTransport error falls back. */
async function aRefusalIsNoFailedDial() {
  idb.clear();
  const w = await carriersWorld("refused", () => Promise.reject(new Error("session closed (code 4)")), async () => true);
  check(!w.dials.includes("tcp") && posted.some((m) => m.kind === "failed") && idb.size === 0, `a refusal fails without the WebSocket (${w.dials}, ${idb.size} remembered)`);
}
await aRefusalIsNoFailedDial();

/** Both carriers failing is a server down: the WebTransport error stands and nothing is remembered. Mutant: the remember call moved ahead of the WebSocket's dial. */
async function bothDownRemembersNothing() {
  idb.clear();
  const w = await carriersWorld("both-down", unreached, () => Promise.reject(new Error("the WebSocket dial failed (code 1006)")));
  const f = posted.find((m) => m.kind === "failed");
  check(w.dials.slice(0, 2).join() === "quic,tcp" && /handshake timed out/.test(f?.reason) && idb.size === 0, `both down: ${w.dials}, "${f?.reason}", ${idb.size} remembered`);
}
await bothDownRemembersNothing();

/** A host remembered within the day dials the WebSocket first, then only a WebTransport probe, still unreached: kept as it was; one remembered two days ago dials WebTransport, and is remembered anew if that is unreached. Mutants: the memory not read; a probe that failed forgetting the host. */
async function aRememberedHostDialsTheWebSocketFirst() {
  idb.clear();
  const at = Date.now() - 3_600_000;
  idb.set("pacs.invalid", at);
  const fresh = await carriersWorld("remembered", unreached, async () => true);
  check(fresh.dials.join() === "tcp,quic" && posted.some((m) => m.kind === "frame") && idb.get("pacs.invalid") === at, `remembered an hour ago: ${fresh.dials}`);
  idb.set("pacs.invalid", Date.now() - 2 * 86_400_000);
  const stale = await carriersWorld("remembered-stale", async () => true, async () => true);
  check(stale.dials.join() === "quic", `remembered two days ago: ${stale.dials}`);
  idb.set("pacs.invalid", Date.now() - 2 * 86_400_000);
  await carriersWorld("remembered-stale-unreached", unreached, async () => true);
  check(Date.now() - idb.get("pacs.invalid") < 1000, "a stale host unreached again is remembered anew");
}
await aRememberedHostDialsTheWebSocketFirst();

/** A remembered host whose WebSocket fails dials WebTransport, and on success is forgotten: the way back. Mutant: the WebSocket's failure thrown as is. */
async function aRememberedWebSocketThatFailsComesBack() {
  idb.clear();
  idb.set("pacs.invalid", Date.now());
  const w = await carriersWorld("come-back", async () => true, () => Promise.reject(new Error("the WebSocket dial failed (code 1006)")));
  check(w.dials.join() === "tcp,quic" && posted.some((m) => m.kind === "frame") && idb.size === 0, `back on WebTransport: ${w.dials}, ${idb.size} remembered`);
}
await aRememberedWebSocketThatFailsComesBack();

/** A remembered host whose WebTransport probe reaches the server is forgotten: the next page dials WebTransport first. This page stays on the WebSocket. Mutant: a probe that reached the server not forgetting. */
async function aRememberedHostsProbeComesBack() {
  idb.clear();
  idb.set("pacs.invalid", Date.now());
  const w = await carriersWorld("probe-back", () => Promise.resolve({ close() {} }), async () => true);
  check(w.dials.join() === "tcp,quic" && posted.some((m) => m.kind === "frame") && idb.size === 0, `a probe that reaches: ${w.dials}, ${idb.size} remembered`);
}
await aRememberedHostsProbeComesBack();

/** A session closed under an ask (a network change, an outage) is re-dialled over WebTransport first; its fallback keeps the page on the WebSocket but remembers nothing. Mutants: every fallback remembered; any loss, not only silence, moving the page. */
async function aRedialsFallbackIsNotRemembered() {
  idb.clear();
  let gone = null;
  const closed = { ...alive(false), close() {}, requestFrame: () => Promise.reject(new Error((gone = "session closed"))), stats: () => ({ closed: gone, lastByteAt: 0 }) };
  const w = await carriersWorld("redial-fallback", (n) => (n === 1 ? Promise.resolve(closed) : unreached()), async () => true);
  check(w.dials.join() === "quic,quic,tcp" && posted.some((m) => m.kind === "frame") && idb.size === 0, `a re-dial's fallback: ${w.dials}, ${idb.size} remembered`);
}
await aRedialsFallbackIsNotRemembered();

/** A WebTransport session proved silent with frames owed is re-dialled over the WebSocket for the rest of the page, unremembered. Mutant: the stall's proof not setting the page's carrier. */
async function aSilentSessionRedialsOverTheWebSocket() {
  idb.clear();
  const w = await carriersWorld("stalled", async () => false, async () => true, { stallMs: 20, redialMs: 1, tries: 3 });
  check(w.dials.join() === "quic,tcp" && posted.some((m) => m.kind === "frame") && idb.size === 0, `a silent session: ${w.dials}, ${idb.size} remembered`);
}
await aSilentSessionRedialsOverTheWebSocket();

/** Until this world dials the WebSocket, so no later world's carrier takes its dial: a carrier module is read at its first dial. */
const dialledTcp = async (w) => {
  for (let n = 0; n < 100 && !w.dials.includes("tcp"); n++) await new Promise((r) => setTimeout(r, 10));
};

/** Silence under a network switch since the last session was dropped — a new connection type, or `offline` where the browser has no connection API, during the session or while it is dialled, the first dial or a re-dial — re-dials over WebTransport; the next session's silence with no event still moves the page to the WebSocket. A switch during a re-dial's failed attempt counts for the session a later attempt opens. Mutants: the event not recorded; the record not cleared by the next session; the record cleared when a dialled session is adopted; cleared after a re-dial's `connect` returns. */
async function aSwitchsSilenceKeepsWebTransport() {
  for (const [event, when] of [["change", "session"], ["offline", "session"], ["change", "dial"], ["offline", "dial"], ["change", "re-dial"], ["offline", "re-dial"]]) {
    idb.clear();
    const network = event === "change" ? Object.assign(new EventTarget(), { type: "wifi" }) : undefined;
    const scope = new EventTarget();
    Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection: network }, configurable: true });
    const quietScope = globalThis.addEventListener;
    globalThis.addEventListener = scope.addEventListener.bind(scope);
    const fire = (type) => {
      if (network) network.type = type;
      (network ?? scope).dispatchEvent(new Event(event));
    };
    const switched = (n) => {
      if (when === "dial") return n === 1 && fire("cellular");
      if (n === 1) setTimeout(() => fire("cellular"), 5);
      if (when === "re-dial" && n === 2) fire("wifi");
    };
    const w = await carriersWorld(`switch-${event}-${when}`, async (n) => (switched(n), false), async () => true, { stallMs: 20, redialMs: 1, tries: 3 });
    await dialledTcp(w);
    globalThis.addEventListener = quietScope;
    const expected = when === "re-dial" ? "quic,quic,quic,tcp" : "quic,quic,tcp";
    check(w.dials.join() === expected && posted.some((m) => m.kind === "frame"), `${event} during the ${when}: each switch's silence re-dials WebTransport, a later silence the WebSocket (${w.dials})`);
  }
}
await aSwitchsSilenceKeepsWebTransport();

/** Where the browser has no connection API (Safari, every iPhone), `online` and the page back from away (the consumer's `check`) count as a switch: that silence re-dials WebTransport, a later one the WebSocket; with no event the silence moves the page at once. Mutants: `online` not recorded; `check` only watching. */
async function aSwitchWithoutATypeKeepsWebTransport() {
  for (const event of ["online", "check", "none"]) {
    idb.clear();
    const scope = new EventTarget();
    Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2 }, configurable: true });
    const quietScope = globalThis.addEventListener;
    globalThis.addEventListener = scope.addEventListener.bind(scope);
    const fire = () => (event === "check" ? onmessage({ data: { kind: "check" } }) : event === "online" && scope.dispatchEvent(new Event("online")));
    const w = await carriersWorld(`no-type-${event}`, async (n) => (n === 1 && setTimeout(fire, 5), false), async () => true, { stallMs: 20, redialMs: 1, tries: 3 });
    await dialledTcp(w);
    globalThis.addEventListener = quietScope;
    const expected = event === "none" ? "quic,tcp" : "quic,quic,tcp";
    check(w.dials.join() === expected && posted.some((m) => m.kind === "frame"), `no connection type, ${event} during the session: ${w.dials}, expected ${expected}`);
  }
}
await aSwitchWithoutATypeKeepsWebTransport();

/** A `change` that keeps the connection's type — a new estimate, every `change` of desktop Chromium, which has no type — leaves the silence rule as it was: the page moves to the WebSocket. Mutant: every `change` counted as a switch. */
async function anEstimateLeavesTheSilenceRule() {
  for (const type of ["wifi", undefined]) {
    idb.clear();
    const network = Object.assign(new EventTarget(), { type });
    Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection: network }, configurable: true });
    const estimate = () => setTimeout(() => network.dispatchEvent(new Event("change")), 5);
    const w = await carriersWorld(`estimate-${type}`, async (n) => (n === 1 && estimate(), false), async () => true, { stallMs: 20, redialMs: 1, tries: 3 });
    await dialledTcp(w);
    check(w.dials.join() === "quic,tcp" && posted.some((m) => m.kind === "frame"), `type ${type}: an estimate's change leaves the silence on the WebSocket (${w.dials})`);
  }
}
await anEstimateLeavesTheSilenceRule();

/** The first dial's WebSocket URL carries its `exact=`, and a re-dial after a lost session keeps it on the transport file's URLs, WebSocket's included: the file names the view alone. Mutants: `keepExact` returns `url`; the first dial's `wsUrl: cfg.wsUrl`. */
async function aRedialKeepsTheExactFile() {
  const fresh = async () => new Response(JSON.stringify({ wt_url: "https://fresh.invalid/v?digest=00", ws_url: "wss://fresh.invalid/v", cert_sha256: "cd" }));
  const w = await transportFileWorld("file-exact", { wsUrl: "wss://x.invalid/v" }, async () => alive(true), fresh, "https://x.invalid/v?exact=EXAC");
  check(w.wsUrls[0] === "wss://x.invalid/v?exact=EXAC", `the first dial's WebSocket URL carried exact= (${w.wsUrls})`);
  check(w.dials[1] === "https://fresh.invalid/v?digest=00&exact=EXAC", `a re-dial kept exact= (${w.dials})`);
  check(w.wsUrls[1] === "wss://fresh.invalid/v?exact=EXAC", `its WebSocket URL kept exact= (${w.wsUrls})`);
}
await aRedialKeepsTheExactFile();

/** An exact ask lost with its session is asked again on the re-dialled one and decodes there; never failed to the consumer. Mutant: the loss failed, as a refusal. */
async function aLostExactAskIsAskedAgain() {
  const made = handDecoders();
  let closed = null;
  const dying = { ...alive(false), stats: () => ({ closed, lastByteAt: performance.now() }), requestFrame: () => ((closed = "Connection lost."), Promise.reject(new Error("session closed: Connection lost."))) };
  const w = await changeWorld("exact-lost", { decoders: 1 }, async (n) => (n === 1 ? dying : alive(true)));
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16)] } });
  await onmessage({ data: { kind: "ask", index: 10 } });
  for (let n = 0; n < 50 && !made.at(-1)?.decoding.length; n++) await new Promise((r) => setTimeout(r, 10));
  check(w.dials.length === 2 && made.at(-1).decoding[0]?.index === 10, `the exact ask went out again on the second session (dials ${w.dials.length}, decoding ${made.at(-1)?.decoding.map((m) => m.index)})`);
  check(!posted.some((m) => m.kind === "failed" && m.index === 10), `the lost exact ask was not failed (${JSON.stringify(posted.filter((m) => m.kind === "failed"))})`);
}
await aLostExactAskIsAskedAgain();

/** Every session the page dialled but does not use is closed: a `change` to a new network while a command's own dial (its
 *  session found closed) is still under way dials beside it, and the older dial's session is closed when it lands, not
 *  adopted. Mutants: the epoch check before `adopt` dropped; `resume` joining the dial under way (one dial at a time). */
async function aChangeDuringACommandsDialLeavesOneSession() {
  let free = () => {};
  const closing = { closed: null };
  const w = await changeWorld("change-during-dial", {}, async (n) => {
    if (n === 2) await new Promise((r) => { free = r; });
    return n === 1 ? { ...alive(true), stats: () => ({ closed: closing.closed, lastByteAt: 0 }) } : alive(true);
  }, "wifi");
  closing.closed = "the server went (code 0)";
  void onmessage({ data: { kind: "ask", index: 0 } });
  await waitMs(10);
  w.change("cellular");
  await waitMs(20);
  free();
  await landed(0);
  await waitMs(20);
  const unclosed = w.dials.map((_, i) => i + 1).filter((n) => !w.closedAt.some(([c]) => c === n));
  check(w.dials.length === 3 && unclosed.join() === "3", `every session but the one in use is closed: ${w.dials.length} dials, sessions ${unclosed} are open`);
  await onmessage({ data: { kind: "close" } });
}
await aChangeDuringACommandsDialLeavesOneSession();

/** A first dial refused, then a command's own dial opens a session during the wait before the next try: that try dials
 *  nothing more, so the page holds one session and no other is left open. */
async function aCommandsSessionDuringTheFirstDialsWaitIsTheOne() {
  const w = { dials: 0, closed: [] };
  globalThis.fakeTransport = {
    connect: async () => {
      const n = ++w.dials;
      if (n === 1) throw new Error("refused");
      return { ...alive(true), close: () => w.closed.push(n) };
    },
  };
  const transport = "data:text/javascript,export const TransportSession = globalThis.fakeTransport; // first-dial-wait";
  posted.length = 0;
  await import("./downloader.js?first-dial-wait");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 100 } } } });
  const dialled = onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await waitMs(10);
  await onmessage({ data: { kind: "ask", index: 0 } });
  await landed(0);
  await dialled;
  const open = [2, 3].slice(0, w.dials - 1).filter((n) => !w.closed.includes(n));
  check(w.dials === 2 && open.length === 1, `the command's session is the one: ${w.dials} dials, sessions ${open} left open`);
  await onmessage({ data: { kind: "close" } });
}
await aCommandsSessionDuringTheFirstDialsWaitIsTheOne();

/** A `change` while a command's dial hangs on the old network dials the new one within `redialMs` and serves the ask on it,
 *  not after the hanging dial settles; that dial's session, when it lands, is closed. Mutant: the change joins the dial under way. */
async function aChangeDuringAHangingDialDialsTheNewNetwork() {
  const redialMs = 50;
  let free = () => {};
  const closing = { closed: null };
  const w = await changeWorld("change-during-hanging-dial", { survival: { stallMs: 60_000, redialMs } }, async (n) => {
    if (n === 2) await new Promise((r) => { free = r; });
    return n === 1 ? { ...alive(true), stats: () => ({ closed: closing.closed, lastByteAt: 0 }) } : alive(true);
  }, "wifi");
  closing.closed = "the server went (code 0)";
  void onmessage({ data: { kind: "ask", index: 0 } });
  await waitMs(10);
  const changedAt = performance.now();
  w.change("cellular");
  await landed(0);
  const servedWhileHanging = posted.some((m) => m.kind === "frame" && m.index === 0);
  check(w.dials.length === 3 && w.dialledAt[2] - changedAt < redialMs, `the new network dialled within redialMs (${w.dials.length} dials, ${(w.dialledAt[2] - changedAt).toFixed(0)} ms)`);
  check(servedWhileHanging, "the ask was served while the old network's dial still hung");
  free();
  await waitMs(20);
  const unclosed = w.dials.map((_, i) => i + 1).filter((n) => !w.closedAt.some(([c]) => c === n));
  check(unclosed.join() === "3", `the hanging dial's session closed when it landed: sessions ${unclosed} are open`);
  await onmessage({ data: { kind: "close" } });
}
await aChangeDuringAHangingDialDialsTheNewNetwork();

/** A `change` while a resume's own dial hangs on the old network (a silent session's, so the page holds none) dials the new
 *  one within `redialMs` and serves the ask on it; the hanging dial's session, when it lands, is closed. Mutant: the
 *  change does not overtake the resume's dial. */
async function aChangeDuringAResumesHangingDialDialsTheNewNetwork() {
  const redialMs = 50;
  let free = () => {};
  const w = await changeWorld("change-during-resume-dial", { survival: { stallMs: 50, redialMs } }, async (n) => {
    if (n === 2) await new Promise((r) => { free = r; });
    return n === 1 ? { ...alive(false), stats: () => ({ closed: null, lastByteAt: 0 }) } : alive(true);
  }, "wifi");
  void onmessage({ data: { kind: "ask", index: 0 } });
  for (let n = 0; n < 50 && w.dials.length < 2; n++) await waitMs(10);
  const changedAt = performance.now();
  w.change("cellular");
  await landed(0);
  const served = posted.some((m) => m.kind === "frame" && m.index === 0);
  check(w.dials.length === 3 && w.dialledAt[2] - changedAt < redialMs, `the new network dialled within redialMs of the change during the resume's dial (${w.dials.length} dials, ${(w.dialledAt[2] - changedAt).toFixed(0)} ms)`);
  check(served, "the ask was served while the resume's dial on the old network still hung");
  free();
  await waitMs(20);
  const unclosed = w.dials.map((_, i) => i + 1).filter((n) => !w.closedAt.some(([c]) => c === n));
  check(unclosed.join() === "3", `the resume's hanging dial's session closed when it landed: sessions ${unclosed} are open`);
  await onmessage({ data: { kind: "close" } });
}
await aChangeDuringAResumesHangingDialDialsTheNewNetwork();

/** A resume's WebTransport dial overtaken by a change and then failing unreached changes nothing the current session
 *  reads: no WebSocket dial, the consumer told nothing but WebTransport, and the next change dials WebTransport. Mutant:
 *  `dialEither`'s epoch test dropped. */
async function anOvertakenUnreachedDialLeavesTheCarrier() {
  idb.clear();
  const network = Object.assign(new EventTarget(), { type: "wifi" });
  const scope = new EventTarget();
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection: network }, configurable: true });
  const quietScope = globalThis.addEventListener;
  globalThis.addEventListener = scope.addEventListener.bind(scope);
  let fail = () => {};
  const w = await carriersWorld("overtaken-unreached", async (n) => {
    if (n === 2) { await new Promise((r) => { fail = r; }); return unreached(); }
    return true;
  }, async () => true, { stallMs: 60_000, redialMs: 1, tries: 3 });
  globalThis.addEventListener = quietScope;
  const change = (to) => { network.type = to; network.dispatchEvent(new Event("change")); };
  change("cellular");
  await waitMs(20);
  change("wifi");
  await waitMs(20);
  fail();
  await waitMs(30);
  const last = posted.findLast((m) => m.kind === "carrier");
  check(w.dials.join() === "quic,quic,quic", `no WebSocket dial after the overtaken dial failed unreached (${w.dials})`);
  check(last?.overWebSocket === false, `the consumer is last told WebTransport (${JSON.stringify(last)})`);
  change("cellular");
  await waitMs(30);
  check(w.dials[3] === "quic", `the next change dials WebTransport first (${w.dials})`);
  await onmessage({ data: { kind: "close" } });
}
await anOvertakenUnreachedDialLeavesTheCarrier();

/** A resume's dial overtaken by a change and then ended by its deadline leaves the next dial's deadline as it was.
 *  Mutant: `openSession`'s epoch test dropped. */
async function anOvertakenTimedOutDialLeavesTheDeadline() {
  let end = () => {};
  const w = await changeWorld("overtaken-timed-out", { survival: { stallMs: 60_000, redialMs: 1, dialMs: 5000 } }, async (n) => {
    if (n === 2) await new Promise((_, reject) => { end = () => reject(Object.assign(new Error("held"), { name: "DialTimeoutError" })); });
    return alive(true);
  }, "wifi");
  w.change("cellular");
  await waitMs(20);
  w.change("wifi");
  await waitMs(20);
  end();
  await waitMs(20);
  w.change("cellular");
  await waitMs(20);
  check(w.dials.length === 4 && w.deadlines[3] === 5000, `the dial after an overtaken timed-out one keeps its 5000 ms deadline (${w.deadlines})`);
  await onmessage({ data: { kind: "close" } });
}
await anOvertakenTimedOutDialLeavesTheDeadline();

/** A change while a resume's dial still reads the transport file overtakes it: when the read lands and its WebTransport
 *  dial fails unreached, it dials no WebSocket. Mutant: the epoch read where the dial starts, not where the resume did. */
async function aDialOvertakenDuringItsReadLeavesTheCarrier() {
  idb.clear();
  const network = Object.assign(new EventTarget(), { type: "wifi" });
  const scope = new EventTarget();
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection: network }, configurable: true });
  const quietScope = globalThis.addEventListener;
  globalThis.addEventListener = scope.addEventListener.bind(scope);
  const file = () => new Response(JSON.stringify({ wt_url: "https://pacs.invalid:4433/", cert_sha256: "ab" }));
  let land = () => {};
  let reads = 0;
  globalThis.fetch = () => (++reads === 1 ? new Promise((r) => { land = () => r(file()); }) : Promise.resolve(file()));
  const w = await carriersWorld("overtaken-reading", async (n) => (n === 3 ? unreached() : true), async () => true,
    { stallMs: 60_000, redialMs: 1, tries: 3 }, { transportFile: "https://pacs.invalid/wt/dev-transport.json" });
  globalThis.addEventListener = quietScope;
  const change = (to) => { network.type = to; network.dispatchEvent(new Event("change")); };
  change("cellular");
  await waitMs(20);
  change("wifi");
  await waitMs(20);
  land();
  await waitMs(30);
  const last = posted.findLast((m) => m.kind === "carrier");
  check(reads === 2 && !w.dials.includes("tcp") && last?.overWebSocket === false, `no WebSocket dial after a dial overtaken during its read failed unreached (${reads} reads, dials ${w.dials}, last ${JSON.stringify(last)})`);
  await onmessage({ data: { kind: "close" } });
}
await aDialOvertakenDuringItsReadLeavesTheCarrier();

/** An exact frame its decoder fails is failed to the consumer by name, whatever the view's group length, and the exact
 *  decoder goes on taking exact frames: the view's groups are not the exact frames', each a keyframe of its own. */
async function aFailedExactFrameIsFailedNotStranded() {
  const made = handDecoders();
  await changeWorld("defect-exact-failed", { decoders: 1, groupLength: 4, frameCount: 10 }, async () => alive(true));
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16), "1".repeat(16)] } });
  const exact = made.at(-1);
  await onmessage({ data: { kind: "ask", index: 11 } });
  for (let n = 0; n < 50 && !exact.decoding.length; n++) await waitMs(5);
  exact.fail();
  await settle();
  const failure = posted.find((m) => m.kind === "failed" && m.index === 11);
  check(failure && !exact.terminated, `the failed exact frame 11 is failed to the consumer (${JSON.stringify(failure)}), its decoder kept (terminated: ${exact.terminated})`);
  await onmessage({ data: { kind: "ask", index: 10 } });
  for (let n = 0; n < 20 && !exact.decoding.length; n++) await waitMs(5);
  const next = made.find((d) => d !== exact && d.decoding.some((m) => m.index === 10)) ?? exact;
  check(!next.terminated && next.decoding[0]?.index === 10, `the next exact frame reaches a live decoder (decoding ${next.decoding.map((m) => m.index)}, terminated: ${next.terminated})`);
  for (const m of exact.decoding.splice(0)) exact.onmessage({ data: { kind: "done", index: m.index } });
  await onmessage({ data: { kind: "close" } });
}
await aFailedExactFrameIsFailedNotStranded();

/** An exact decoder that crashes is replaced as a view decoder is: the exact frame it held is answered (failed by name),
 *  and the next exact frame decodes on a live decoder rather than being posted to the terminated one. */
async function aCrashedExactDecoderIsReplaced() {
  const made = handDecoders();
  await changeWorld("defect-exact-crash", { decoders: 1 }, async () => alive(true));
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16), "1".repeat(16)] } });
  const exact = made.at(-1);
  await onmessage({ data: { kind: "ask", index: 10 } });
  for (let n = 0; n < 50 && !exact.decoding.length; n++) await waitMs(5);
  exact.crash();
  await settle();
  check(posted.some((m) => m.kind === "failed" && m.index === 10), `the exact frame the crash took is answered (${JSON.stringify(posted.filter((m) => m.kind === "failed"))})`);
  await onmessage({ data: { kind: "ask", index: 11 } });
  await settle();
  const live = made.filter((d) => !d.terminated && d.decoding.some((m) => m.index === 11));
  check(live.length === 1, `the next exact frame reaches a live decoder (${made.map((d) => `${d.terminated ? "dead" : "live"}:${d.decoding.map((m) => m.index)}`)})`);
  for (const d of live) for (const m of d.decoding.splice(0)) d.onmessage({ data: { kind: "done", index: m.index } });
  await onmessage({ data: { kind: "close" } });
}
await aCrashedExactDecoderIsReplaced();

/** An exact frame failed by its decoder, then a crash of that decoder, is failed once: the crash fails only what it took. Mutant: `held` emptied on `done` only. */
async function anExactFrameFailedThenACrashIsFailedOnce() {
  const made = handDecoders();
  await changeWorld("exact-failed-then-crash", { decoders: 1 }, async () => alive(true));
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16), "1".repeat(16)] } });
  const exact = made.at(-1);
  await onmessage({ data: { kind: "ask", index: 10 } });
  await onmessage({ data: { kind: "ask", index: 11 } });
  for (let n = 0; n < 50 && exact.decoding.length < 2; n++) await waitMs(5);
  exact.fail();
  await settle();
  exact.crash();
  await settle();
  const failures = posted.filter((m) => m.kind === "failed").map((m) => m.index);
  check(failures.sort().join() === "10,11", `each frame is failed once, 10 by its decode and 11 by the crash (${failures})`);
  for (const d of made) for (const m of d.terminated ? [] : d.decoding.splice(0)) d.onmessage({ data: { kind: "done", index: m.index } });
  await onmessage({ data: { kind: "close" } });
}
await anExactFrameFailedThenACrashIsFailedOnce();

/** An exact frame on the wire when its decoder crashes is posted to the respawned decoder, not the terminated one. Mutant: `askExact` reads the decoder before its wire wait. */
async function anExactFrameOnTheWireWhenItsDecoderCrashesReachesTheNewOne() {
  const made = handDecoders();
  const held = [];
  await changeWorld("exact-crash-during-wire", { decoders: 1 }, async () => ({ ...alive(true), requestFrame: (i) => new Promise((r) => held.push(() => r({ frameIndex: i, bytes: new Uint8Array(4), timing: {} }))) }));
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16)] } });
  const exact = made.at(-1);
  void onmessage({ data: { kind: "ask", index: 10 } });
  for (let n = 0; n < 50 && !held.length; n++) await waitMs(5);
  exact.crash();
  await settle();
  held.shift()?.();
  for (let n = 0; n < 50 && !made.some((d) => d !== exact && d.decoding.length); n++) await waitMs(5);
  const live = made.filter((d) => !d.terminated && d.decoding.some((m) => m.index === 10));
  check(held.length === 0 && live.length === 1, `the frame reaches a live decoder (${made.map((d) => `${d.terminated ? "dead" : "live"}:${d.decoding.map((m) => m.index)}`)})`);
  for (const d of live) for (const m of d.decoding.splice(0)) d.onmessage({ data: { kind: "done", index: m.index } });
  await onmessage({ data: { kind: "close" } });
}
await anExactFrameOnTheWireWhenItsDecoderCrashesReachesTheNewOne();

/** An exact decoder that answers nothing for `decodeMs` is replaced and its frame answered. Mutant: `askExact` does not arm the deadline. */
async function aHungExactDecoderIsReplaced() {
  const made = handDecoders();
  await changeWorld("exact-hang", { decoders: 1, survival: { stallMs: 60_000, redialMs: 1, decodeMs: 50 } }, async () => alive(true));
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16)] } });
  const exact = made.at(-1);
  await onmessage({ data: { kind: "ask", index: 10 } });
  for (let n = 0; n < 50 && !exact.decoding.length; n++) await waitMs(5);
  await waitMs(400);
  check(posted.some((m) => m.kind === "failed" && m.index === 10) || exact.terminated, `a hung exact decoder is answered (terminated ${exact.terminated}, made ${made.length})`);
  await onmessage({ data: { kind: "close" } });
}
await aHungExactDecoderIsReplaced();

/** An exact frame asked of an exact decoder that crashed before it came up is failed by name, not posted to it. Mutant: no `d.lost` check after `await d.up`. */
async function anExactDecoderThatNeverCameUpFailsItsFrames() {
  const made = handDecoders();
  await changeWorld("exact-never-up", { decoders: 1, survival: { stallMs: 60_000, redialMs: 1, decodeMs: 50 } }, async () => alive(true));
  const sent = onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16)] } });
  const exact = made.at(-1);
  const heard = exact.onmessage;
  exact.onmessage = (e) => e.data.kind !== "ready" && heard(e);
  exact.crash();
  await sent;
  await onmessage({ data: { kind: "ask", index: 10 } });
  await waitMs(400);
  check(posted.some((m) => m.kind === "failed" && m.index === 10), `an exact decoder that never came up: frame 10 answered (made ${made.length})`);
  await onmessage({ data: { kind: "close" } });
}
await anExactDecoderThatNeverCameUpFailsItsFrames();

/** A resume's WebSocket fallback dial overtaken by a change and then landing leaves the carrier on WebTransport: the consumer is last told so and the next change dials WebTransport first. */
async function anOvertakenFallbackDialLeavesTheCarrier() {
  idb.clear();
  const network = Object.assign(new EventTarget(), { type: "wifi" });
  const scope = new EventTarget();
  Object.defineProperty(globalThis, "navigator", { value: { hardwareConcurrency: 2, connection: network }, configurable: true });
  const quietScope = globalThis.addEventListener;
  globalThis.addEventListener = scope.addEventListener.bind(scope);
  let land = () => {};
  const w = await carriersWorld("overtaken-fallback", async (n) => (n === 2 ? unreached() : true),
    async () => { await new Promise((r) => { land = r; }); return true; }, { stallMs: 60_000, redialMs: 1, tries: 3 });
  globalThis.addEventListener = quietScope;
  const change = (to) => { network.type = to; network.dispatchEvent(new Event("change")); };
  change("cellular");
  await waitMs(20);
  change("wifi");
  await waitMs(20);
  land();
  await waitMs(30);
  const last = posted.findLast((m) => m.kind === "carrier");
  check(last?.overWebSocket === false, `an overtaken fallback dial: the consumer is last told WebTransport (${JSON.stringify(last)})`);
  change("cellular");
  await waitMs(30);
  check(w.dials[4] === "quic", `an overtaken fallback dial: the next change dials WebTransport first (${w.dials})`);
  await onmessage({ data: { kind: "close" } });
}
await anOvertakenFallbackDialLeavesTheCarrier();

/** An exact ask whose session is gone and whose re-dials all fail is failed to the consumer as lost, not refused, saying so: its wait ends and it may be asked again. */
async function anExactAskWithNoSessionIsFailed() {
  handDecoders();
  const gone = { ...alive(false), stats: () => ({ closed: "Connection lost.", lastByteAt: performance.now() }) };
  await changeWorld("exact-no-session", { decoders: 1 }, async (n) => (n === 1 ? gone : Promise.reject(new Error("unreachable"))));
  await onmessage({ data: { kind: "exact", from: 10, decoder: { codec: "htj2k" }, digests: ["0".repeat(16)] } });
  await onmessage({ data: { kind: "ask", index: 10 } });
  const said = () => posted.find((m) => m.kind === "failed" && m.index === 10);
  for (let n = 0; n < 300 && !said(); n++) await new Promise((r) => setTimeout(r, 10));
  check(/no session/.test(said()?.reason) && said().lost === true, `the exact ask with no session was failed as such (${JSON.stringify(said())})`);
}
await anExactAskWithNoSessionIsFailed();

console.log(failed ? `${failed} failed` : "downloader decoder count, timed-out ask, frames owed through failing dials all arriving, a frame ending the re-dials' spacing, a dial held back past its deadline, only a timed-out dial lengthens the next up to its cap, a re-dial held past the wait followed at once, a run waiting on a dial issued once, the decoder pool, lost decodes, refill points, ports held, a want's order and its replacement, held frames ending a run, the next run after its run's last owed frame, a landed frame not asked again, its first frame landing last, a frame not owed, a head past the run's next asked, a late frame of an ended run still wanted, the lab's stamps on the telemetry, none on a frame, a short want riding the dial, a head crossing twice decoded once, a jump into a group decoded from its keyframe, a frame asked during a fill decoded once, the cache: a kept frame, keyframe and want not asked, a restarted group's kept frames read, the copy taken once decoded, a lost decoder's frames asked again, what is kept, writes after the fill, a second ask, a read in flight, the opening run, keep-ahead: runs, a group a run, a kept frame reached, written during the keep part, a failed first decode, a refused run, a frame the cache cannot keep, a failed write, a failed decode in a group, the link and the wire time, a rest joined to its prefix, a prefix read from the cache, what the consumer hears is kept, a cache that cannot open, the scroll's backlog, a frame overtaken when its run ends decoded, a frame kept for its successor asked after a resume, an ended frame nothing waits on asked again, a network change: dialled while the session is open, idle too, every idle change, a dead network's dials ending, sessions dying before a frame dialled apart, on online not offline, nothing on an unknown type, only on a new network, a network's arrival ending the wait after a refused dial, the transport file read after a failed dial and not waited on, the first dial's WebSocket URL and a re-dial keeping exact=, a lost exact ask asked again, a lost decode whose re-dial fails, the WebSocket after an unreached dial and not after a refusal, a blip at open not remembered, a refused IndexedDB, both down, a remembered host and its two ways back, a re-dial's fallback not remembered, a silent session re-dialled over the WebSocket, a switch's silence kept on WebTransport, during the dial and the re-dial too, without a connection type on online and a return, an estimate's not, a write woken by a failed run, an exact entry asked beside the fill, an exact frame kept and read again, a session's end heard once, one session left open after a change during a dial, a refused first dial or a dial hanging at a change, an exact frame failed or crashed answered once and its kept copy dropped, a frame on the wire when its decoder crashes reaching the new one, a hung exact decoder replaced, one that never came up failing its frames, a resume's included, an overtaken dial's fallback and deadline, during its read too, an overtaken fallback dial leaving the carrier, an exact ask with no session failed, the list in place of asks and a frame wanted back asked by name, a re-dial sent the whole list, a frame dropped from it not owed, a keep part keeping its asks: ok");
process.exit(failed ? 1 : 0);
