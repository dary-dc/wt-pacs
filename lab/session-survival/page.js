/**
 * One variant, one fill, against the real server through the relay: the page records when each frame
 * landed and run.mjs cuts the path under it. `built` is the client as it is; `today` turns
 * resumption off and does what a page could do without it — re-ask once the transport says the
 * fill is gone. docs/ARCHITECTURE.md §The measurement this owes
 */
const q = new URLSearchParams(location.search);
/** `client=` loads another copy of the client — a mutant a cell built, or a past revision — and its downloader by the `worker.js` beside it. */
const { DownloaderClient } = await import(q.get("client") || "/client/transport/consumer.js");
const WORKER = q.get("client") ? new URL("worker.js", new URL(q.get("client"), location.href)).pathname : "/lab/session-survival/worker.js";
const variant = q.get("variant") || "built";
/** `quick` is the same code with a tighter wait: what the default costs, not a proposed default. */
const SURVIVAL = { today: false, built: undefined, quick: { stallMs: 1000 } };
// Unknown variants (a recycle cell's) are the client as it is.
const FILL = Number(q.get("fill") || 80);
/** `asks=K` asks for frames 0..K-1 at once instead of filling: each settles its own promise. */
const ASKS = Number(q.get("asks") || 0);
/** `pace=MS` asks for frames 0..fill-1 one every MS ms, a reader stepping through: the session is busy across a handover or a switch. */
const PACE = Number(q.get("pace") || 0);
/** `jump=F:J` with a pace: once frame F has landed, frame J is asked at once and the pace goes on from J + 1. */
const JUMP = q.get("jump") ? q.get("jump").split(":").map(Number) : null;
/** `recycle=N` swaps the session before N bytes; `sha=1` hashes every frame once the fill is done. */
const RECYCLE = Number(q.get("recycle") || 0) || undefined;
const SHA = q.get("sha") === "1";
/** One of `allowed`, or absent; any other value refuses the run by name, so a typo cannot run as the baseline. */
function option(key, allowed) {
  const value = q.get(key);
  if (value !== null && !allowed.includes(value)) throw new Error(`${key}=${value} is not one of ${allowed.join(", ")}`);
  return value ?? undefined;
}
/** `change=redial|recycle` dials at a network change; `follow=always|failure` reads the transport file before each re-dial, or only after a failed one. Absent, the client as it is. */
const CHANGE = option("change", ["redial", "recycle"]);
const FOLLOW = option("follow", ["always", "failure"]);
const bodies = new Map();

const at = () => performance.timeOrigin + performance.now();
const frames = [];
/** The worker's rows (observe.js) and pairs of the shared clock with the wall clock, which the phone's own log is on. */
const events = [];
new BroadcastChannel("wtpacs-events").onmessage = (e) => events.push(e.data);
const clock = [{ at: at(), wall: Date.now() }];
const failures = [];
const logEl = document.getElementById("log");
const log = (s) => { logEl.textContent += s + "\n"; };

let client = null;
let retry = 0;

/** Today's page learns its fill is gone only when the transport says so, and asks for the rest. */
function askAgain() {
  clearTimeout(retry);
  retry = setTimeout(() => {
    const have = new Set(frames.map((f) => f.i));
    const missing = [];
    for (let i = 0; i < FILL; i++) if (!have.has(i)) missing.push(i);
    if (missing.length) {
      log(`re-asking for ${missing.length} frames`);
      client.want(missing);
    }
  }, 0);
}

let issuedAt = 0;

/** The transport file's `h3_url`, fetched beside the fill: when each part of its body landed, and how it ended. */
async function readBeside(url) {
  const read = { url, startedAt: at(), parts: [], bytes: 0, endedAt: null, error: null };
  const stop = new AbortController();
  const limit = setTimeout(() => stop.abort(new Error("not done in 150 s")), 150000);
  try {
    const reader = (await fetch(url, { cache: "no-store", signal: stop.signal })).body.getReader();
    for (let r = await reader.read(); !r.done; r = await reader.read()) {
      read.bytes += r.value.byteLength;
      read.parts.push([Math.round(at()), read.bytes]);
    }
  } catch (e) {
    read.error = String(e?.message ?? e);
  }
  clearTimeout(limit);
  read.endedAt = at();
  return read;
}
let beside = null;

async function finish() {
  clock.push({ at: at(), wall: Date.now() });
  const { resumedAt, recycledAt } = await client.telemetry();
  const last = Math.max(...frames.map((f) => f.at));
  const sha = {};
  for (const [i, b] of bodies) {
    const d = new Uint8Array(await crypto.subtle.digest("SHA-256", b));
    sha[i] = [...d].map((x) => x.toString(16).padStart(2, "0")).join("");
  }
  const h3 = beside && await beside;
  globalThis.__wtpacsResult = {
    variant, h3, frames, failures, resumedAt, recycledAt, issuedAt, sha, events, clock, spanMs: frames.length ? Math.round(last - issuedAt) : null,
  };
  globalThis.__wtpacsDone = true;
  client.close();
  log(`done: ${frames.length}/${FILL} frames, ${failures.length} failures, ${resumedAt.length} resumes`);
}

const cfg = await (await fetch("/wt/dev-transport.json")).json();
if (cfg.h3_url) beside = readBeside(cfg.h3_url);
client = await DownloaderClient.connect(cfg.wt_url, cfg.cert_sha256, {
  port: new Worker(WORKER, { type: "module" }),
  decode: false,
  decoders: 0,
  survival: SURVIVAL[variant],
  recycleAtBytes: RECYCLE,
  networkChange: CHANGE,
  transportFile: FOLLOW ? new URL("/wt/dev-transport.json", location.href).href : undefined,
  transportFileOnFailure: FOLLOW === "failure" || undefined,
  onFrame: (f) => {
    frames.push({ i: f.frameIndex, at: at() });
    if (SHA) bodies.set(f.frameIndex, f.bytes);
    globalThis.__wtpacsFrames = frames.length;
    if (frames.length >= FILL) finish();
  },
  onError: (e) => {
    failures.push({ i: e.frameIndex, at: at(), reason: e.reason });
    if (variant === "today") askAgain();
  },
});
globalThis.__wtpacsReadyAt = at();
globalThis.__wtpacsReady = true;
if (PACE) {
  log(`variant ${variant}, one ask every ${PACE} ms for ${FILL} frames${JUMP ? `, from ${JUMP[0]} to ${JUMP[1]}` : ""}`);
  issuedAt = at();
  let asked = 0;
  let settled = 0;
  let paced = false;
  let landed;
  const jumpNow = new Promise((r) => { landed = r; });
  const settle = () => { settled += 1; globalThis.__wtpacsFrames = frames.length; if (paced && settled === asked) finish(); };
  const ask = (i) => {
    const askedAt = at();
    (globalThis.__wtpacsAsks ??= {})[i] = askedAt;
    asked += 1;
    client.requestFrame(i).then(
      () => { frames.push({ i, at: at(), askedAt }); if (JUMP && i === JUMP[0]) landed("jump"); settle(); },
      (e) => { failures.push({ i, at: at(), askedAt, reason: String(e.message) }); settle(); },
    );
  };
  let jumped = !JUMP;
  for (let i = 0; i < FILL; i++) {
    ask(i);
    const tick = new Promise((r) => setTimeout(() => r("tick"), PACE));
    if (!jumped && (await Promise.race([tick, jumpNow])) === "jump") {
      jumped = true;
      i = JUMP[1] - 1;
    } else {
      await tick;
    }
  }
  paced = true;
  if (settled === asked) finish();
} else if (ASKS) {
  log(`variant ${variant}, asking for ${ASKS} frames at once`);
  const t0 = at();
  issuedAt = t0;
  await Promise.all([...Array(ASKS).keys()].map((i) => client.requestFrame(i).then(
    () => frames.push({ i, at: at() }),
    (e) => failures.push({ i, at: at(), reason: String(e.message), afterMs: Math.round(at() - t0) }),
  )));
  globalThis.__wtpacsFrames = frames.length;
  finish();
} else {
  log(`variant ${variant}, filling ${FILL} frames`);
  issuedAt = at();
  client.want([...Array(FILL).keys()]);
}
