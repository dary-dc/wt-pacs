// node client/transport/downloader.test.mjs — decoders a start makes, a timed-out ask, lost decodes; no browser.
import v8 from "node:v8";
import vm from "node:vm";
globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
const posted = [];
globalThis.postMessage = (m) => posted.push(m);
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
}
await aTimedOutAskIsResumed();

/** An ask whose session is lost and whose re-dials all fail is failed as lost, so the view asks it again while it wants it. */
async function aRedialThatFailsIsLost() {
  let dials = 0;
  globalThis.fakeTransport = {
    connect: async () => {
      if (++dials > 1) throw new Error("no route");
      return {
        requestFrame: (i) => Promise.reject(Object.assign(new Error(`timeout waiting for frame ${i}`), { name: "FrameTimeoutError" })),
        stats: () => ({ closed: null, lastByteAt: performance.now() }),
        fillFrames() {},
        endStream: async () => {},
        close() {},
      };
    },
  };
  // Its own URL: a data: module is cached by URL, and the one above binds the transport that answers.
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // redial-fails`;
  posted.length = 0;
  await import("./downloader.js?redial-fails");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 60_000, redialMs: 1, tries: 2 } } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await onmessage({ data: { kind: "ask", index: 0 } });
  for (let n = 0; n < 50 && !posted.some((m) => m.kind === "failed"); n++) await new Promise((r) => setTimeout(r, 10));
  const f = posted.find((m) => m.kind === "failed" && m.index === 0);
  check(f?.lost === true, `a frame failed by re-dials run out is marked lost (${JSON.stringify(f)})`);
}
await aRedialThatFailsIsLost();

/** Wanted frames still owed when the re-dials run out are failed as lost, as an owed ask is. */
async function aWantOwedWhenRedialsRunOutIsLost() {
  let dials = 0;
  globalThis.fakeTransport = {
    connect: async () => {
      if (++dials > 1) throw new Error("no route");
      return {
        requestFrame: () => new Promise(() => {}),
        stats: () => ({ closed: null, lastByteAt: 0 }),
        fillFrames() {},
        endStream: async () => {},
        close() {},
      };
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // fill-redial-fails`;
  posted.length = 0;
  await import("./downloader.js?fill-redial-fails");
  await onmessage({ data: { kind: "start", config: { decode: false, decoders: 0, transport, survival: { stallMs: 20, redialMs: 1, tries: 2 } } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await onmessage({ data: { kind: "want", indices: [1, 2] } });
  for (let n = 0; n < 100 && posted.filter((m) => m.kind === "failed").length < 2; n++) await new Promise((r) => setTimeout(r, 10));
  const fs = [1, 2].map((i) => posted.find((m) => m.kind === "failed" && m.index === i));
  check(fs.every((f) => f?.lost === true), `wanted frames failed by re-dials run out are marked lost (${JSON.stringify(fs)})`);
}
await aWantOwedWhenRedialsRunOutIsLost();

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
    check(fs.every((f) => f?.lost === true), `${label}: its frames, failed by its own re-dial, are marked lost (${JSON.stringify(fs)})`);
  }
}
await aCommandsOwnRedialThatFailsIsLost();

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
const frame = (i) => ({ frameIndex: i, bytes: new Uint8Array(4), timing: {} });

for (const opts of [{}, { idleDecoderMs: 20 }]) {
  posted.length = 0;
  const fed = handFed();
  const made = handDecoders();
  const tag = `g${Object.keys(opts).length}`;
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${tag}`;
  await import(`./downloader.js?${tag}`);
  await onmessage({ data: { kind: "start", config: { ...opts, decoders: 1, groupLength: 4, frameCount: 8, transport, decoderWorker: "x", survival: false } } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  await onmessage({ data: { kind: "want", indices: [...Array(8).keys()] } });
  fed.fill(frame(0)); await settle();
  made[0].finish(); await settle();
  await onmessage({ data: { kind: "ack", index: 0 } });
  await new Promise((r) => setTimeout(r, 60));
  fed.fill(frame(1)); await settle(); await settle();
  const decoding = made.flatMap((w) => w.decoding.map((m) => m.index));
  console.log(JSON.stringify(opts), "decoders made", made.length, "terminated", made.filter((w) => w.terminated).length, "decoding", decoding, "failed", posted.filter((m) => m.kind === "failed").map((m) => [m.index, m.reason]));
}
process.exit(0);
