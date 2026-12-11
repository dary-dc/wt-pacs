// node lab/decode-fail-ranked/probe.mjs [p1,p2,p3] — DECODE-FAIL-RANKED-FIX-REVIEW's probes of the kept frame: a recycle, re-dials run out, silence.
globalThis.onmessage ??= null;
globalThis.addEventListener ??= () => {};
const posted = [];
globalThis.postMessage = (m) => posted.push(m);

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};
const settle = () => new Promise((r) => setTimeout(r, 0));
const frame = (i) => ({ frameIndex: i, bytes: new Uint8Array(4), timing: {} });

function world(name, { tries = 2, stallMs = 60_000, recycleAtBytes, decoders = 1, failDialsAfter = Infinity, silentAt = null } = {}) {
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
      if (sessions.length >= failDialsAfter) throw new Error("no route");
      const s = { closed: null, asks: [], owed: new Map(), onFill: null, last: performance.now() };
      sessions.push(s);
      return {
        requestFrame: (i) => new Promise((resolve, reject) => (s.asks.push(i), s.owed.set(i, { resolve, reject }))),
        stats: () => ({ closed: s.closed, lastByteAt: silentAt ? s.last : performance.now() }),
        fillFrames: (from, to, onFrame) => (s.fills = [...(s.fills ?? []), [from, to]], (s.onFill = onFrame)),
        endStream: async () => {},
        releaseWireBuffer() {},
        close() { s.closed ??= { reason: "closed by the client" }; },
      };
    },
  };
  const transport = `data:text/javascript,export const TransportSession = globalThis.fakeTransport; // ${name}`;
  const config = { transport, survival: { stallMs, redialMs: 1, tries }, decoders, perDecoder: 8, decoderWorker: "x", groupLength: 8, frameCount: 64, recycleAtBytes };
  return { dispatched, sessions, transport, config, name };
}

/** The review's scenario up to the jump: 0, 1, 3 of the run 0-15 land, then a want of 48-55. */
async function upToTheJump(w) {
  await import(`../../client/transport/downloader.js?${w.name}`);
  await onmessage({ data: { kind: "start", config: w.config } });
  await onmessage({ data: { kind: "dial", url: "https://x.invalid/", certHash: "ab" } });
  posted.length = 0;
  await onmessage({ data: { kind: "want", indices: [...Array(16).keys()] } });
  const [first] = w.sessions;
  for (const i of [0, 1, 3]) first.onFill(frame(i));
  await settle();
  await onmessage({ data: { kind: "want", indices: [...Array(8).keys()].map((k) => 48 + k) } });
  return first;
}
async function serveAll(w, from = 1) {
  for (let k = 0; k < 40; k++) {
    for (const s of w.sessions.slice(from)) for (const [i, o] of s.owed) (s.owed.delete(i), o.resolve(frame(i)));
    const s = w.sessions.at(-1);
    for (const [a, b] of s.fills?.splice(0) ?? []) for (let i = a; i <= b; i++) s.onFill(frame(i));
    await settle();
  }
}

/** P1: a recycle while frame 2 is kept on the wire asks 2 on the new session; 0-15 all decode after a scroll back. */
async function p1() {
  const w = world("p1", { recycleAtBytes: 60 });
  const first = await upToTheJump(w);
  first.owed.get(48).resolve(frame(48));
  for (let k = 0; k < 10 && w.sessions.length < 2; k++) await settle();
  await settle();
  const second = w.sessions[1];
  check(second?.asks.includes(2), `P1 recycle: the new session asks 2 (${second?.asks}; sessions ${w.sessions.length}; recycled ${posted.some((m) => m.kind === "recycled")})`);
  await serveAll(w);
  await onmessage({ data: { kind: "want", indices: [...Array(16).keys()] } });
  await serveAll(w);
  const failed = posted.filter((m) => m.kind === "failed");
  const missing = [...Array(16).keys()].filter((i) => !w.dispatched.includes(i));
  check(failed.length === 0 && missing.length === 0, `P1 recycle: none failed (${failed.map((m) => m.index)}), none missing (${missing})`);
}

/** P2: the session lost and every re-dial refused: frame 2 is failed by name, not left silent. */
async function p2() {
  const w = world("p2", { failDialsAfter: 1, tries: 2 });
  const first = await upToTheJump(w);
  first.owed.get(48).resolve(frame(48));
  await settle();
  first.closed = { reason: "the peer went away" };
  first.owed.get(49).reject(new Error("the session closed"));
  for (let k = 0; k < 20; k++) await settle();
  const failed = posted.filter((m) => m.kind === "failed").map((m) => m.index);
  check(failed.includes(2), `P2 re-dials run out: frame 2 failed by name (failed ${failed})`);
}

/** P3: everything asked has landed, only the kept frame 2 is owed, and the session goes silent: the stall resumes and asks 2. */
async function p3() {
  const w = world("p3", { stallMs: 40, silentAt: true });
  const first = await upToTheJump(w);
  for (let k = 0; k < 20; k++) {
    for (const [i, o] of first.owed) (first.owed.delete(i), o.resolve(frame(i)));
    await settle();
  }
  for (let k = 0; k < 40 && w.sessions.length < 2; k++) await new Promise((r) => setTimeout(r, 20));
  const second = w.sessions[1];
  check(second?.asks.includes(2), `P3 silence with only 2 owed: a resumed session asks 2 (${second?.asks}; sessions ${w.sessions.length})`);
}

for (const p of (process.argv[2] ?? "p1,p2,p3").split(",")) await ({ p1, p2, p3 })[p]();
console.log(failed ? `${failed} failed` : "probes ok");
process.exit(failed ? 1 : 0);
