/**
 * The downloader: one worker owns the session, every frame's record and the queue.
 * Data takes the shortest path — pixels go decoder → consumer over a port handed out here —
 * and control has one owner. docs/ARCHITECTURE.md
 */
import { openCache } from "./cache.js";

/** The transport is a seam: a third implementation plugs in here. docs/CLIENTS.md §The seam */
const DEFAULT_TRANSPORT = "/client/transport/ts/dist/session.js";
const carriers = new Map();
const carrier = async (url) => carriers.get(url) ?? carriers.set(url, (await import(url)).TransportSession).get(url);
/** Set once this page's dials go to `cfg.fallback`, the WebSocket: docs/transport/evidence/websocket-fallback.md §Built */
let overWebSocket = false;

/** clock.js's `now`, not imported: an import is one more fetch before this worker starts. */
const now = () => performance.timeOrigin + performance.now();
/** Epoch ms of this worker's start, for the lab's ledger; the telemetry reply carries them: docs/client/evidence/view-worker-start.md §The view worker's start, timed. */
const boot = { downloaderEvaluated: now() };
/** The page, or the view worker over the port the page links it to: docs/client/evidence/frame-store-owner.md §3, *Built*. */
let consumer = null;
const toConsumer = (m, transfer = []) => (consumer ?? globalThis).postMessage(m, transfer);

let session = null;
/**
 * A third decoder helps on four cores, not on two: docs/ARCHITECTURE.md §Resources. `askDepth`, a want's D_min:
 * docs/adr/client-window-depth.md
 */
let cfg = { decoders: Math.min(3, navigator.hardwareConcurrency || 3), decode: true, perDecoder: 2, survival: true, askDepth: 4 };
/** ms, and how many re-dials. `cfg.survival` as an object overrides them; `false` turns all but `decodeMs` off. */
// A decode deadline firing `frozenMs` late found this thread stopped (a hidden page): docs/reviews/hidden-page-decode.md
const deadlines = { stallMs: 3000, redialMs: 1000, tries: 6, dialMs: 5000, decodeMs: 10_000, frozenMs: 1000 };
/** A frame lost with its decoder this many times fails by name. docs/ARCHITECTURE.md §The downloader */
const ATTEMPTS = 2;
/** Past the longest hold a browser puts on a dial, 60 s at up to 1.5 times. docs/ARCHITECTURE.md §Re-dial and re-issue */
const MAX_DIAL_MS = 120_000;
let dial = null;
let dialling = null;
/** Set once the page's own pair has been dialled: every later dial reads `cfg.transportFile` first. */
let dialled = false;
let asksInFlight = 0;
// The dial and the decoders start together; dispatch waits on this, the dial does not.
let decodersUp = false;
let decoderLoss = "none is configured";
let spawned = 0;
/** The session's identity: `+1` when one is declared dead, so its callbacks become no-ops. */
let epoch = 0;
let resuming = null;
/** Re-dials since a frame arrived or an idle re-dial opened: a session that dies before delivering spends them too. */
let redials = 0;
/** Epoch ms of each resume and each recycle, answered in `telemetry`. */
const resumedAt = [];
const recycledAt = [];
let stall = null;
/** Since when this session has owed work, 0 when it owes none; and the silence after it that condemns the session. */
let owedSince = 0;
let quietMs = 0;
/** ms a dial may take, doubled by each dial it ends: the browser holds dials back after failed ones. docs/ARCHITECTURE.md §Re-dial and re-issue */
let dialMs = 0;
/** Envelope bytes the live session has delivered, and the dial of its replacement once one is under way. */
let sessionBytes = 0;
/** When the last frame's bytes, any frame's, were all here: a frame's wire time starts at its ask or there, the later. */
let lastByteAt = 0;
let recycling = null;
/** Set by `close`: a dial that opens after it is closed, not adopted. */
let closed = false;

const decoders = [];
/** Lab flag `startOnNeed`: the decoder coming up. */
let growing = null;
/** index → { state, priority, stamps, bytes, decoder, attempts }. State: wire | reading | queued | decoding, the last until the page acknowledges it. */
const records = new Map();
const queue = { ask: [], fill: [] };
/** Fill frames the consumer wants and the wire has not delivered; never one an ask carries, which the ask settles. */
const wanted = new Set();
/** The consumer's want, in its order, each frame until its bytes are here. docs/client/evidence/frame-store-owner.md §3, *Built* */
let order = new Set();
/** The want's decode part, whole, each frame to its place in it: `order` loses each frame as it comes in hand, this does not. */
let decodeAt = new Map();
/** False only while no frame of the want is kept and unread and none was read for one: `serveKept` then has nothing to do. */
let keptForWant = false;
/** A level series' prefixes, kept for the session so a rest asked again still finds its own; rests landed before it. client/README.md §Deliveries */
const prefixes = new Map();
const parked = new Map();
/** Fills put on the wire. */
let runs = 0;
/** A run the want's head left, owed until an ask lands behind it: what the run wrote is here by then. docs/WIRE.md §An ask during a fill */
const ended = new Set();
/** The series' kept coded frames (client/transport/cache.js), once `start` has opened them; null with no `cfg.cache`. */
let cache = null;
let opened = null;
/** index → bytes: a copy of what went to a decoder, kept once the decode did not fail. */
const copies = new Map();
/** Resolved when nothing is owed, queued or decoding: the cache writes to disk then, never during a fill. */
let quietNow = null;
/** Under `cfg.keepMs`: the want past its first `decodeFirst` frames, fetched a group a run and kept coded. docs/client/evidence/ask-model.md §12.1 */
let keepOrder = [];
/** Frames the keep part asks no more: refused by the wire, or asked once already. */
const unkept = new Set();
/** Set once the cache did not keep a kept frame: the keep part asks nothing more. ask-model.md §12.12 R2 */
let keepStopped = false;
const refetched = new Set();
/** Keyframes of the groups decoded again from the keyframe: a decode failing inside one again fails, so a frame that never decodes ends. */
const regrouped = new Set();
/** Entries from `from` are the view's exact frames, asked beside the want on a decoder of their own. docs/client/evidence/exact-frames-as-further-indexes.md */
let exact = null;
/** The latest run's coded bytes over its first frame to its last, in bytes per ms; and every frame arrived. */
let goodput = 0;
const arrivals = { bytes: 0, frames: 0 };
/** Control messages sent and their bytes, each with its 4 B length. */
const sent = { messages: 0, bytes: 0 };
const tally = (msg) => {
  sent.messages += 1;
  sent.bytes += 4 + new TextEncoder().encode(JSON.stringify(msg)).length;
};

/** Ends the wait after a failed dial: a network to dial on has arrived. */
let networkArrived = () => {};

/** `ms`, or until a network arrives if sooner: docs/transport/evidence/redial-after-a-drop.md §5 */
const sleepUnlessNetwork = (ms) => new Promise((r) => {
  networkArrived = r;
  setTimeout(r, ms);
});

/** `lost`: the session went and its re-dials failed, so the view asks it again while it wants it (docs/client/design.md §Decided). */
function fail(index, reason, lost = false) {
  if (records.get(index)?.priority === "keep") return void unkeep(index);
  records.delete(index);
  wanted.delete(index);
  order.delete(index);
  toConsumer({ kind: "failed", index, reason, lost });
  serveWant();
  wakeIfQuiet();
  watch();
}

/** Asks come before fill frames; a frame already in hand moves up rather than being re-asked. */
function promote(index) {
  const at = queue.fill.indexOf(index);
  if (at < 0) return;
  queue.fill.splice(at, 1);
  enqueue(index, "ask");
  records.get(index).priority = "ask";
  // A left frame waiting for the want waits no more.
  pump();
}

/** Frames per group, a keyframe at every multiple of it. docs/av1/adr-unit.md §3 */
const groupLength = () => cfg.groupLength ?? 1;
const isKey = (index) => index % groupLength() === 0;

/** In hand: read, queued or decoding. A frame on the wire is not, an ask ending its run. */
const held = (index) => records.has(index) && records.get(index).state !== "wire";

/** A frame a decoder takes on from where it is: one is due it next, or it or its predecessor is in hand. */
const takenOn = (index) => decoders.some((d) => d.next === index) || held(index) || held(index - 1);

/** Every frame of every group `indices` touch, in the order they touch them: from the keyframe, or from the group's first index a decoder takes on. */
function wholeGroups(indices) {
  const g = groupLength();
  if (g === 1) return indices;
  const first = new Map();
  for (const i of indices) first.set(i - (i % g), Math.min(i, first.get(i - (i % g)) ?? i));
  const out = [];
  for (const [key, i] of first) for (let j = takenOn(i) ? i : key; j < Math.min(key + g, cfg.frameCount); j++) out.push(j);
  return out;
}

/** A decoder still owed the next frame of its group takes no other keyframe: a frame the want holds is owed with no record, an ended run's. */
const holdsAGroup = (d) => d.next !== null && !isKey(d.next) && (records.has(d.next) || order.has(d.next));

/** A keyframe to the least busy free decoder; any other frame only to the one that took the frame before it. */
function decoderFor(index) {
  if (!isKey(index)) return decoders.find((d) => d.next === index && d.outstanding < cfg.perDecoder);
  let best = null;
  for (const d of decoders) {
    if (!d.live || d.outstanding >= cfg.perDecoder || holdsAGroup(d)) continue;
    if (!best || d.outstanding < best.outstanding) best = d;
  }
  return best;
}

/** A frame whose predecessor will never reach a decoder cannot decode: it fails by name. */
const orphaned = (index) => !isKey(index) && !records.has(index - 1) && !decoders.some((d) => d.next === index);

/** A fill frame the decode part has left waits while one of its frames decodes: docs/client/evidence/return-seen-wait.md */
const waitsForWant = (index, rec) =>
  rec.priority === "fill" && !decodeAt.has(index) && [...decodeAt.keys()].some((i) => records.get(i)?.state === "decoding" && !records.get(i).decoded);

/** Never leave a decoder idle: up to `perDecoder` outstanding each. docs/decode/README.md §Dispatch */
function pump() {
  if (!decodersUp) return;
  if (decoders.length === 0) return failQueued();
  for (const q of [queue.ask, queue.fill]) {
    for (let at = 0; at < q.length && decoders.some((d) => d.outstanding < cfg.perDecoder); ) {
      const index = q[at];
      const rec = records.get(index);
      if (!rec || rec.state !== "queued") {
        q.splice(at, 1);
        continue;
      }
      if (orphaned(index)) {
        q.splice(at, 1);
        fail(index, `frame ${index - 1} of its group did not decode`);
        continue;
      }
      const d = !waitsForWant(index, rec) && decoderFor(index);
      if (!d) {
        at += 1;
        continue;
      }
      q.splice(at, 1);
      dispatch(d, index, rec);
    }
  }
  grow();
  serveKept();
}

/** Lab flag `startOnNeed`: one decoder at the start, and frames still queued after a dispatch add one, up to `cfg.decoders`. docs/ARCHITECTURE.md §How many */
function grow() {
  if (!cfg.startOnNeed || growing || queue.ask.length + queue.fill.length === 0 || decoders.length >= cfg.decoders) return;
  const d = spawn();
  growing = d;
  d.up.then(() => {
    // A decoder that failed to come up blocks further growth: the next would fail the same way.
    if (d.lost) return;
    growing = null;
    decoders.push(d);
    pump();
  });
}

function dispatch(d, index, rec) {
  rec.state = "decoding";
  rec.decoder = d;
  rec.stamps.dispatched = now();
  rec.stamps.decoder = d.id;
  d.outstanding += 1;
  if (d.outstanding === 1) arm(d);
  d.next = index + 1;
  if (cache && !cache.has(index)) copies.set(index, rec.bytes.slice());
  d.worker.postMessage(
    { kind: "decode", index, key: isKey(index), bytes: rec.bytes, stamps: rec.stamps },
    [rec.bytes.buffer],
  );
  rec.bytes = null;
}

function failQueued() {
  for (const index of queue.ask.splice(0).concat(queue.fill.splice(0))) {
    if (records.has(index)) fail(index, `no decoder: ${decoderLoss}`);
  }
}

/** A decoder that never came up leaves the pool; with none left, the start has failed. */
function lose(d, reason) {
  // Not terminated: it ends with this worker, as every decoder does. docs/ARCHITECTURE.md §Closing a client
  d.lost = true;
  d.ready();
  if (!decoders.includes(d)) return;
  decoders.splice(decoders.indexOf(d), 1);
  if (decoders.length > 0) return;
  decoderLoss = reason;
  toConsumer({ kind: "failed", index: -1, reason });
  pump();
}

function addToFill(indices, askMs) {
  for (const i of wholeGroups(indices)) {
    if (records.has(i) || fromCache(i, "fill")) continue;
    record(i, "fill", askMs);
    wanted.add(i);
  }
}

function record(index, priority, askMs) {
  const stamps = { ask: askMs, lastByte: 0, dispatched: 0, decodeStart: 0, decodeEnd: 0 };
  records.set(index, { state: "wire", priority, stamps, attempts: 0 });
}

/** A frame's bytes are here: straight to the consumer, or into the queue for a decoder. */
function arrived(index, frame) {
  boot.firstIn ??= now();
  redials = 0;
  wanted.delete(index);
  sessionBytes += frame.bytes.length + 8;
  arrivals.bytes += frame.bytes.length;
  arrivals.frames += 1;
  const since = lastByteAt;
  lastByteAt = now();
  if (cfg.recycleAtBytes && sessionBytes >= 0.75 * cfg.recycleAtBytes) startRecycle();
  if (!cfg.levels) landed(index, frame, since);
  else layered(index, frame, since);
  watch();
}

function layered(index, frame, since) {
  const F = cfg.levels.frames;
  if (index >= F) return prefixes.has(index - F) ? landed(index, joined(index - F, frame), since) : void parked.set(index - F, frame);
  const prefix = frame.bytes.slice();
  landed(index, frame, since);
  prefixed(index, prefix, since);
}

/** Frame `i`'s prefix, from the wire or the cache, kept for the session; its rest landed if it came first. */
function prefixed(i, bytes, since = lastByteAt) {
  prefixes.set(i, bytes);
  const rest = parked.get(i);
  parked.delete(i);
  if (rest) landed(i + cfg.levels.frames, joined(i, rest), since);
}

/** Frame `i`'s prefix and its rest as one codestream, the rest's wire buffer back to the ring. */
function joined(i, rest) {
  const head = prefixes.get(i);
  const bytes = new Uint8Array(head.length + rest.bytes.length);
  bytes.set(head);
  bytes.set(rest.bytes, head.length);
  session?.releaseWireBuffer(rest.bytes.buffer);
  return { ...rest, bytes };
}

function landed(index, frame, since) {
  const rec = records.get(index);
  // A late frame of an ended run, its record forgotten, is dropped but stays wanted: docs/client/evidence/ask-order-during-fill.md §Experiment 2, *Run*;
  // so is a second copy of a frame in hand, a head that crossed on the run and on its ask.
  if (rec?.state !== "wire") return;
  if (keptAhead(rec, index)) return void keepAhead(index, frame.bytes);
  order.delete(index);
  if (rec.priority === "ask") forgetEnded();
  rec.stamps.lastByte = lastByteAt;
  rec.stamps.wireMs = lastByteAt - Math.max(rec.stamps.ask, since);
  inHand(index, rec, frame.bytes);
}

function inHand(index, rec, bytes) {
  if (!cfg.decode) {
    records.delete(index);
    toConsumer({ kind: "frame", index, pixels: bytes, wireBytes: bytes.length, stamps: rec.stamps }, [bytes.buffer]);
    return void serveWant();
  }
  rec.bytes = bytes;
  rec.state = "queued";
  enqueue(index, rec.priority);
  serveWant();
  pump();
}

/** A frame the cache holds and no record covers is read, never asked: docs/client/evidence/cache-plan.md §11.6 */
function fromCache(index, priority) {
  if (!cache?.has(index) || records.has(index)) return false;
  record(index, priority, now());
  read(index, records.get(index));
  return true;
}

/** A read refused (gone, or its digest wrong) sends the frame to the wire once. */
async function read(index, rec) {
  rec.state = "reading";
  const bytes = await cache.read(index);
  if (records.get(index) !== rec) return;
  if (bytes) {
    rec.stamps.cacheRead = now();
    const prefix = cfg.levels && index < cfg.levels.frames ? bytes.slice() : null;
    inHand(index, rec, bytes);
    return void (prefix && prefixed(index, prefix));
  }
  toConsumer({ kind: "uncached", index });
  rec.state = "wire";
  toWire(index, rec, `frame ${index}'s kept copy was refused`);
}

/** A want replaces the order and nothing else: what is owed stays owed. */
function setWant(indices, decodeFirst = indices.length) {
  order = new Set(wholeGroups(indices.slice(0, decodeFirst)));
  decodeAt = new Map([...order].map((i, at) => [i, at]));
  keptForWant = true;
  keepOrder = cfg.keepMs > 0 && cache ? indices.slice(decodeFirst).filter((i) => !order.has(i)) : [];
  serveWant();
}

/** The keep part, once the decode part owes nothing and a run has been timed: one group a run, as far as goodput × `cfg.keepMs` bytes. */
function serveKeep() {
  if (keepStopped || !keepOrder.length || wanted.size || asksInFlight || owedAsks().length || !session || session.stats().closed) return;
  const frameBytes = arrivals.bytes / arrivals.frames;
  if (cache.room() < groupLength() * frameBytes) return;
  const askable = (i) => !cache.has(i) && !records.has(i) && !unkept.has(i);
  const next = keepOrder.slice(0, goodput && Math.floor((goodput * cfg.keepMs) / frameBytes)).find(askable);
  if (next === undefined) return;
  for (const i of wholeGroups([next]).filter(askable)) {
    record(i, "keep", now());
    wanted.add(i);
  }
  issueFill();
}

/** A keep-part frame is kept, not decoded, unless the decode part wants it by now; a kept frame it wants later is read from the cache, so a group's chain holds. */
function keptAhead(rec, index) {
  if (rec.priority !== "keep") return false;
  if (order.has(index)) rec.priority = "fill";
  return rec.priority === "keep";
}

function keepAhead(index, bytes) {
  records.delete(index);
  toCache(index, bytes, true);
  unkept.add(index);
  keepStopped ||= !cache.has(index);
  serveWant();
}

/** A keep-part frame the wire refused: dropped, and asked again only once the decode part wants it. */
function unkeep(index) {
  records.delete(index);
  wanted.delete(index);
  unkept.add(index);
  serveWant();
}

function toCache(index, bytes, ahead) {
  cache.write(index, bytes);
  keptForWant ||= order.has(index);
  toConsumer({ kind: "cached", index, ahead, kept: cache.has(index), waitingPeak: cache.waitingPeak() });
}

/**
 * The want's next frames, at G = 1 as many as the decoders take, read from the cache in its order, the first D_min at
 * ask priority. A frame read for an earlier want and not yet with a decoder leaves the queue once outside them, its bytes
 * still kept: docs/client/evidence/cache-plan.md §11.16
 */
function serveKept() {
  if (!cache || !keptForWant) return;
  // Neither frames the wire owes nor frames awaiting their ack take a decoder's turn: counted, they would leave the decoders idle.
  const owed = (i) => (order.has(i) && cache.has(i) && !held(i)) || ["queued", "reading"].includes(records.get(i)?.state);
  // In groups, a decoder's chain needs its group read whole: the bound slowed the fill, cache-plan.md §11.16.
  const take = cfg.decode && groupLength() === 1 ? decoders.length * cfg.perDecoder : Infinity;
  // `order` keeps the want's order, so its walk stops at `take`; frames in hand have left it and are merged in by place.
  const found = new Set();
  for (const i of order) {
    if (found.size === take) break;
    if (owed(i)) found.add(i);
  }
  for (const i of records.keys()) if (decodeAt.has(i) && owed(i)) found.add(i);
  const next = [...found].sort((a, b) => place(a) - place(b)).slice(0, take);
  const near = new Set(next);
  const left = new Set();
  for (const i of [...queue.ask, ...queue.fill]) if (!near.has(i) && !groupNear(i, near) && !begun(i) && unqueue(i)) left.add(i);
  if (left.size) order = new Set([...decodeAt.keys()].filter((i) => order.has(i) || left.has(i)));
  next.forEach((i, at) => {
    const priority = at < cfg.askDepth ? "ask" : "fill";
    if (fromCache(i, priority)) records.get(i).forWant = true;
    else if (records.get(i)?.forWant) records.get(i).priority = priority;
  });
  // In place: `pump` may be iterating these arrays.
  const queued = [...queue.ask, ...queue.fill].filter((i) => records.get(i)?.state === "queued");
  queued.sort((a, b) => place(a) - place(b));
  for (const p of ["ask", "fill"]) queue[p].splice(0, Infinity, ...queued.filter((i) => records.get(i).priority === p));
  keptForWant = [...records.values()].some((r) => r.forWant);
  for (const i of order) if ((keptForWant ||= cache.has(i))) break;
}

/** A frame's place in the want's decode part; one it does not name comes after all of them. */
const place = (i) => decodeAt.get(i) ?? Infinity;

/** Into its queue in the want's order, behind every frame placed before it. */
function enqueue(index, priority) {
  const q = queue[priority];
  let at = q.length;
  while (at > 0 && place(q[at - 1]) > place(index)) at -= 1;
  q.splice(at, 0, index);
}

/** A frame of its group from `i` on is among `near`: dropping `i` would leave that one without its predecessor. */
function groupNear(i, near) {
  for (let j = i + 1; j < i - (i % groupLength()) + groupLength(); j++) if (near.has(j)) return true;
  return false;
}

/** A decoder is inside `i`'s group, at `i` or before it: its chain reaches `i` only through the queue. */
const begun = (i) => decoders.some((d) => d.next > i - (i % groupLength()) && d.next <= i);

/** A queued frame read for a want leaves for the cache; true when the want holds it, so it is owed again. */
function unqueue(i) {
  if (!records.get(i)?.forWant || records.get(i).state !== "queued") return false;
  records.delete(i);
  return decodeAt.has(i);
}

/** The want's head first: one run while it ascends D_min frames or more and nothing else is owed, else up to D_min asks. */
function serveWant() {
  serveKept();
  for (const i of order) if (held(i)) order.delete(i);
  // Frames the cache holds are read as the decoders free, never asked.
  const wire = [...order].filter((i) => !cache?.has(i));
  if (cfg.wantOnWire) return void sendWant(wire);
  const [head] = wire;
  if (head === undefined) return void serveKeep();
  // Lab key `uncountPastAsks`: asks the want no longer names leave the depth to its own. docs/design/evidence/list-with-a-bound.md §5
  const owed = cfg.uncountPastAsks ? owedAsks().filter((i) => order.has(i)).length : owedAsks().length;
  if (owedAsks().length === 0) forgetEnded();
  if (wanted.size) {
    // The run's next frame is waited for: docs/client/evidence/ask-order-during-fill.md §Experiment 2.
    if (head === Math.min(...wanted)) return;
    // The run no longer serves the head: the next ask ends it on the server.
    for (const i of wanted) ended.add(i);
    wanted.clear();
  }
  // The head is asked at once, so a head the ended run had in flight crosses twice.
  if (ended.delete(head)) records.delete(head);
  const unsent = wire.filter((i) => !records.has(i));
  let inRun = 1;
  runEnd(head, (i) => i === unsent[inRun] && ++inRun);
  // Before the session opens, a want the run covers whole rides the dial however short: docs/client/evidence/frame-store-owner.md §3, *Proposed: the page dials*
  const whole = !session && inRun === unsent.length;
  if (owed === 0 && ended.size === 0 && unsent[0] === head && (inRun >= cfg.askDepth || whole)) {
    addToFill(unsent.slice(0, inRun), now());
    return void issueFill();
  }
  if (!session || session.stats().closed) return;
  for (const i of unsent.slice(0, Math.max(0, cfg.askDepth - owed))) {
    record(i, "ask", now());
    ask(i, session);
  }
}

/** Lab key `wantOnWire`: the want's frames not held, in its order, as one `want` whenever they change but by landing. docs/transport/evidence/want-on-the-wire.md */
let wantSent = { session: null, frames: [] };
function sendWant(wire) {
  if (!session || session.stats().closed) return;
  const owed = wantSent.frames.filter((i) => wanted.has(i));
  if (wantSent.session === session && owed.length === wire.length && owed.every((i, k) => i === wire[k])) return;
  if (named.session !== session) named = { session, frames: new Set() };
  const sent = cfg.wantOnWire === "lessArriving" ? wire.filter((i) => !session.arriving.has(i))
    : cfg.wantOnWire === "newOnly" ? wire.filter((i) => !named.frames.has(i)) : wire;
  const { order, onFrame, onError } = bookWant(wire, sent);
  session.notLanded = (i) => wanted.has(i) && ((wantSent.frames = []), serveWant());
  if (cfg.wantOnWire === "newOnly" && !sent.length && wire.length) return;
  for (const i of sent) named.frames.add(i);
  session.want(order, (f) => (named.frames.delete(f.frameIndex), onFrame(f)), onError);
  watch();
}
/** Lab key `wantOnWire: "newOnly"`: the frames this session's lists named and have not landed. docs/design/evidence/list-every-gesture.md §2 */
let named = { session: null, frames: new Set() };

/** The want before the session opens, to ride the dial as `?want=`; `null` when nothing is owed. */
function openingWant() {
  const wire = [...order].filter((i) => !cache?.has(i) && !held(i));
  return wire.length ? bookWant(wire, wire) : null;
}

/** `wire` recorded as wanted; `sent`, the frames of it named on the wire, as ranges with their handlers. */
function bookWant(wire, sent) {
  for (const i of wanted) if (!wire.includes(i)) (wanted.delete(i), records.delete(i));
  for (const i of wire) if (!records.has(i)) record(i, "fill", now());
  for (const i of wire) wanted.add(i);
  const ep = epoch;
  const order = ranges(sent);
  tally({ op: "want", order });
  wantSent = { session, frames: wire };
  return { order, onFrame: (f) => ep === epoch && arrived(f.frameIndex, f), onError: (i, reason) => ep === epoch && !lost() && wanted.has(i) && fail(i, reason) };
}

/** Distinct `frames` as inclusive ranges, each a run of neighbours, so in one direction. */
function ranges(frames) {
  const out = [];
  for (const i of frames) {
    const r = out.at(-1);
    if (r && Math.abs(i - r[1]) === 1) r[1] = i;
    else out.push([i, i]);
  }
  return out;
}

/** A later frame of its group in hand waits on it, and the server finishes every stream it wrote: docs/adr/stream-shape.md §Decode failures */
const waitedOn = (index) => {
  for (let j = index + 1; !isKey(j); j++) if (held(j)) return true;
  return false;
};

/** A frame waited on stays, owed as an ask, so a resumed or recycled session asks it again. */
function forgetEnded() {
  for (const i of ended) {
    const rec = records.get(i);
    if (rec?.state !== "wire") continue;
    if (waitedOn(i)) rec.priority = "ask";
    else records.delete(i);
  }
  ended.clear();
}

/** The server ends a running fill for an ask, so the remainder is re-issued on the asked frame's envelope head. docs/WIRE.md §An ask during a fill */
async function ask(index, s) {
  const ep = epoch;
  // Released once: a second `stream_frames` for the same remainder ends the first and re-sends what it wrote.
  let holding = true;
  const release = () => {
    if (!holding || ep !== epoch) return;
    holding = false;
    asksInFlight -= 1;
    issueFill();
  };
  asksInFlight += 1;
  watch();
  const promise = requestOnce(s, index, release);
  try {
    const frame = await promise;
    if (ep === epoch) arrived(index, frame);
  } catch (e) {
    if (ep === epoch && !lost(e?.name === "FrameTimeoutError")) {
      fail(index, String(e?.message ?? e));
      pump();
    }
  } finally {
    // A retired session's asks were dropped from the count with it.
    release();
  }
}

/** Asks a session has on the wire: the session refuses a second of the same frame. */
const onWire = new Map();
function requestOnce(s, index, onHead) {
  const held = onWire.get(index);
  if (held?.session === s) return held.promise;
  const promise = s.requestFrame(index, onHead);
  tally({ op: "request_frame", frame: index });
  onWire.set(index, { session: s, promise });
  const forget = () => onWire.get(index)?.promise === promise && onWire.delete(index);
  promise.then(forget, forget);
  return promise;
}

function askFor(s, index) {
  const rec = records.get(index);
  if (rec) rec.forWant = false;
  if (rec?.priority === "ask" || fromCache(index, "ask")) return;
  if (rec?.state === "reading") return void (rec.priority = "ask");
  // In hand already: up the queue. Still owed by the fill: to the wire, where the server serves it next.
  if (rec && rec.state !== "wire") return void promote(index);
  wanted.delete(index);
  if (rec) rec.priority = "ask";
  else record(index, "ask", now());
  ask(index, s);
}

/** The wire carries one contiguous run of what is wanted at a time. docs/ARCHITECTURE.md §The downloader */
function nextRun() {
  if (wanted.size === 0) return null;
  const from = Math.min(...wanted);
  return { from, to: runEnd(from, (i) => wanted.has(i)) };
}

const owes = (from, to) => [...wanted].some((i) => i >= from && i <= to);

/** The contiguous run from `from` over the frames `next` admits. */
function runEnd(from, next) {
  let to = from;
  while (next(to + 1)) to++;
  return to;
}

function fillHandlers(from, to) {
  const ep = epoch;
  let first = 0;
  let bytes = 0;
  return {
    onFrame: (frame) => {
      if (ep !== epoch) return;
      const t = performance.now();
      if (first) bytes += frame.bytes.length;
      else first = t;
      if (frame.frameIndex === to && t > first) goodput = bytes / (t - first);
      const issued = runs;
      const owed = wanted.has(frame.frameIndex);
      arrived(frame.frameIndex, frame);
      // A fill while a frame of this run is in flight would end it on the server and send that frame again.
      if (owed && !owes(from, to) && runs === issued) issueFill();
    },
    // A refused range is one frame_error at `from`, so the run fails whole.
    onError: (_index, reason) => {
      if (ep !== epoch || lost()) return;
      const issued = runs;
      for (let i = from; i <= to; i++) if (wanted.has(i)) fail(i, reason);
      if (runs === issued) issueFill();
    },
  };
}

function issueFill() {
  if (cfg.wantOnWire) return void serveWant();
  if (asksInFlight > 0 || !session || session.stats().closed) return;
  const run = nextRun();
  if (!run) return;
  const { onFrame, onError } = fillHandlers(run.from, run.to);
  session.fillFrames(run.from, run.to, onFrame, onError);
  tally({ op: "stream_frames", from: run.from, to: run.to });
  runs += 1;
  watch();
}


/** No byte for `quietMs` since the oldest work still owed is a dead path; each re-dial it causes doubles the
 *  wait until a session delivers. A frame slower than the wait still moves bytes. docs/ARCHITECTURE.md §Detection by the bytes */
function watch() {
  clearTimeout(stall);
  stall = null;
  if (!cfg.survival || !session) return;
  if (wanted.size === 0 && owedAsks().length === 0) return void (owedSince = 0);
  owedSince ||= performance.now();
  const heardAt = session.stats().lastByteAt ?? 0;
  if (heardAt) quietMs = deadlines.stallMs;
  const quiet = performance.now() - Math.max(heardAt, owedSince);
  if (quiet < quietMs) return void (stall = setTimeout(watch, quietMs - quiet));
  quietMs *= 2;
  lost(true);
}

/** True once the session is being resumed. Silence — the stall's, or a transport's frame timeout — is the
 *  only proof a caller may bring of its own; every other one must see the session already closed. */
function lost(proved, { idle = false } = {}) {
  if (!cfg.survival || !dial || !session) return false;
  if (!proved && !session.stats().closed) return false;
  // A silent session the network did not move is what Safari's stalled WebTransport looks like: the page finishes on the WebSocket.
  if (proved && !idle && !networkMoved && cfg.fallback && !overWebSocket) toConsumer({ kind: "carrier", overWebSocket: (overWebSocket = true) });
  if (!idle) sessionEnded(session);
  resuming ??= resume(idle).finally(() => { resuming = null; });
  return true;
}

/** The page's record of a session's end: closed, with its code where the close carried one, or silent. docs/adr/telemetry-in-production.md §8, `breaks` */
let endedSession = null;
function sessionEnded(s) {
  if (s === endedSession) return;
  endedSession = s;
  const closedBy = s.stats().closed;
  const code = /\(code (\d+)\)/.exec(closedBy)?.[1];
  toConsumer({ kind: "ended", cause: closedBy ? "closed" : "silent", code: code === undefined ? null : Number(code) });
}

const owedAsks = () =>
  [...records].filter(([, r]) => r.state === "wire" && r.priority === "ask").map(([i]) => i);

const reaskOwed = () => { for (const i of owedAsks()) ask(i, session); };

function retire() {
  epoch += 1;
  asksInFlight = 0;
  session.close();
}

/** A session swapped for its replacement before a byte budget runs out, the replacement dialled
 *  while the old one still delivers. docs/ARCHITECTURE.md §Recycling before the stall */
async function recycle() {
  const ep = epoch;
  const next = await openSession(null).catch(() => null);
  if (!next || ep !== epoch || resuming || !session) return void next?.close();
  retire();
  adopt(next);
  reaskOwed();
  issueFill();
  recycledAt.push(now());
}

function startRecycle() {
  recycling ??= recycle().finally(() => { recycling = null; });
}

/** A new connection type, or `offline`, since the last session was dropped, its re-dial included: its silence is the switch's, not a stalled WebTransport's.
 *  A `change` keeping the type is a new estimate (desktop Chromium has no type): not counted. */
let networkMoved = false;

/** The connection's type at the last network event: a `change` that keeps it (a new rtt or downlink estimate) or reaches `none` has no new network to dial on. */
let linkType = navigator.connection?.type;

/** The lab's answers to a network change (`cfg.networkChange`), off unless asked: claude/network-change-theory:docs/transport/evidence/network-change.md §6 */
function networkChanged() {
  const type = navigator.connection?.type;
  if (type !== linkType) networkMoved = true;
  // Unknown types (desktop Chromium) act on every event. docs/queue/SWITCH-ARMS-ADVOCATES/page.md on claude/work-ledger
  const moved = type === undefined || (type !== linkType && type !== "none");
  linkType = type;
  if (moved) networkArrived();
  if (moved && cfg.networkChange === "redial") lost(true, { idle: true });
  if (moved && cfg.networkChange === "recycle" && session) startRecycle();
  watch();
}

/** A new session, then exactly what the records still owe: nothing that arrived is asked twice. `idle` dials even when nothing is owed. */
async function resume(idle) {
  clearTimeout(stall);
  retire();
  session = null;
  networkMoved = false;
  dialling = null;
  while (redials < deadlines.tries) {
    if (closed || (!idle && wanted.size === 0 && owedAsks().length === 0)) return;
    redials += 1;
    const dialledAt = performance.now();
    try {
      await connect();
      if (idle) redials = 0;
      reaskOwed();
      return void resumedAt.push(now());
    } catch {
      // Tries start `redialMs` apart: a dial the browser held that long is tried again at once. docs/transport/evidence/redial-after-a-drop.md §4
      await sleepUnlessNetwork(deadlines.redialMs - (performance.now() - dialledAt));
    }
  }
  redials = 0;
  const reason = "the session was lost and could not be re-dialled";
  for (const i of [...wanted]) fail(i, reason, true);
  for (const [i, rec] of [...records]) if (rec.state === "wire") fail(i, reason, true);
}

function onDone(d) {
  d.outstanding -= 1;
  arm(d);
  pump();
  wakeIfQuiet();
}

const isQuiet = () => [...wanted].every((i) => records.get(i)?.priority === "keep") && queue.ask.length + queue.fill.length === 0 && owedAsks().length === 0 && decoders.every((d) => d.outstanding === 0);

function wakeIfQuiet() {
  if (quietNow && isQuiet()) quietNow = void quietNow.resolve();
}

async function quiet() {
  while (!isQuiet()) await (quietNow ??= Promise.withResolvers()).promise;
}

/** A decoder that owes a frame and answers nothing for `decodeMs` of running time is replaced: the clock restarts at each answer. */
function arm(d) {
  clearTimeout(d.deadline);
  if (d.outstanding === 0) return;
  const due = performance.now() + deadlines.decodeMs;
  d.deadline = setTimeout(() => {
    if (performance.now() - due > deadlines.frozenMs) return arm(d);
    replace(d, `decoder ${d.id} answered nothing in ${deadlines.decodeMs} ms`);
  }, deadlines.decodeMs);
}

/** A crashed or hung decoder, or one whose delivery the page could not read: a fresh one in its place, and every frame it holds unacknowledged asked again. */
function replace(d, reason) {
  if (!d.live) return lose(d, reason);
  if (d.gone) return;
  d.gone = true;
  clearTimeout(d.deadline);
  d.worker.terminate();
  const at = decoders.indexOf(d);
  if (at >= 0) decoders[at] = spawn();
  for (const [index, rec] of records) if (rec.decoder === d) again(index, rec, reason);
}

/** Its coded bytes went with the decoder: dispatched again from their copy or the cache, else asked of the wire again. */
function again(index, rec, reason) {
  rec.attempts += 1;
  if (rec.attempts >= ATTEMPTS) return fail(index, `${reason} (lost ${rec.attempts} times)`);
  rec.decoder = null;
  rec.priority = "ask";
  fromKeyframe(index, reason);
  bytesAgain(index, rec, reason);
}

/** The new decoder holds none of the group: its frames before `index` that no record holds are decoded again, and the page given them twice. */
function fromKeyframe(index, reason) {
  if (isKey(index)) return;
  const key = index - (index % groupLength());
  regrouped.add(key);
  for (let j = key; j < index; j++) {
    if (records.has(j)) continue;
    record(j, "ask", now());
    bytesAgain(j, records.get(j), reason);
  }
}

/** Asked again since its decoder was lost, and a later frame of its group waits on it. */
const isReference = (index) => records.get(index)?.decoder === null && !isKey(index + 1) && records.has(index + 1);

function bytesAgain(index, rec, reason) {
  const copy = copies.get(index);
  copies.delete(index);
  if (copy) return inHand(index, rec, copy);
  if (cache?.has(index)) return read(index, rec);
  rec.state = "wire";
  toWire(index, rec, reason);
}

async function toWire(index, rec, reason) {
  let lost = false;
  const s = await live().catch((err) => void (lost = err instanceof DialError));
  if (records.get(index) !== rec) return;
  if (!s) return fail(index, reason, lost);
  rec.priority = "ask";
  ask(index, s);
}

/** A copy is kept once its decode did not fail: exact, or unchecked as every AV1 view frame is (provisional, cache-plan.md §11.11 question 3). */
function keep({ index, exact }) {
  const copy = copies.get(index);
  copies.delete(index);
  if (copy && (exact === true || exact === "unchecked")) toCache(index, copy, false);
}

/** Under keep-ahead, a kept keyframe whose decode failed leaves the cache and is asked of the wire once: ask-model.md §12.1 rule 4. */
function uncached(index) {
  const rec = records.get(index);
  if (!cfg.keepMs || !rec?.stamps.cacheRead || !isKey(index) || refetched.has(index)) return false;
  refetched.add(index);
  cache.drop(index);
  toConsumer({ kind: "uncached", index });
  rec.decoder = null;
  rec.state = "wire";
  toWire(index, rec, `frame ${index}'s kept copy failed its decode`);
  return true;
}

/** The exact frames' decoder, up before any press; their digests by entry, as a level series' are. */
function exactOn({ from, decoder, digests }) {
  exact = { from, decoder: spawn({ decoder, groupLength: 1, digests: [...Array(from).fill(null), ...digests] }) };
}

/** An exact frame: kept, or straight from the session; to its decoder, never into the want, the groups, the owed count or the fill. */
async function askExact(index) {
  const d = exact.decoder;
  const stamps = { ask: now(), lastByte: 0, dispatched: 0, decodeStart: 0, decodeEnd: 0 };
  let bytes = cache?.has(index) ? await cache.read(index) : null;
  if (!bytes) {
    const s = await live().catch(() => null);
    if (!s) return void fail(index, "no session: its re-dials failed", true);
    // Lost with its session, it is asked again on the next, as an owed ask is.
    const again = (e) => (s !== session || lost(e?.name === "FrameTimeoutError") ? askExact(index) : void fail(index, String(e?.message ?? e)));
    const frame = await requestOnce(s, index).catch(again);
    if (!frame) return;
    bytes = frame.bytes;
    if (cache) copies.set(index, bytes.slice());
  }
  stamps.lastByte = stamps.dispatched = now();
  stamps.wireMs = stamps.lastByte - stamps.ask;
  await d.up;
  d.outstanding += 1;
  d.worker.postMessage({ kind: "decode", index, key: true, bytes, stamps }, [bytes.buffer]);
}

/** A decoder worker, up once `d.up` settles; `start` puts it in the pool at once, `grow` once it is up. */
function spawn(init = { decoder: cfg.decoder, groupLength: cfg.groupLength, digests: cfg.digests }) {
  // The decoder is a seam like the transport: a test points it at a controllable stand-in.
  const worker = new Worker(cfg.decoderWorker ?? new URL("../decode/decoder.js", import.meta.url), { type: "module" });
  const d = { worker, outstanding: 0, next: null, id: spawned++, live: false, deadline: null };
  d.up = new Promise((r) => { d.ready = r; });
  const ch = new MessageChannel();
  // Firefox drops frames in flight once this object is collected: ARCHITECTURE.md §The downloader.
  d.port = ch.port1;
  worker.postMessage({ kind: "init", toConsumer: ch.port1, decoder: init.decoder, groupLength: init.groupLength, digests: init.digests, pixels: cfg.pixels }, [ch.port1]);
  worker.onerror = (e) => {
    e.preventDefault();
    replace(d, `decoder ${d.id} crashed: ${e.message}`);
  };
  worker.onmessageerror = () => replace(d, `a message from decoder ${d.id} could not be read`);
  worker.onmessage = (e) => {
    if (e.data.buffer) session?.releaseWireBuffer(e.data.buffer);
    if (e.data.kind === "done") {
      keep(e.data);
      const rec = records.get(e.data.index);
      if (rec) rec.decoded = true;
      onDone(d);
    }
    else if (e.data.kind === "ready") {
      d.live = true;
      d.ready();
      pump();
    }
    else if (e.data.kind === "init-failed") lose(d, e.data.reason);
    else if (e.data.kind === "failed") {
      // The decoder's chain inside the group is broken, as a stall's flush breaks it: av1-webcodecs.js `STALL_MS`.
      if (!isKey(e.data.index) && !regrouped.has(e.data.index - (e.data.index % groupLength()))) return void replace(d, e.data.reason);
      copies.delete(e.data.index);
      if (!uncached(e.data.index)) fail(e.data.index, e.data.reason);
      onDone(d);
    }
  };
  toConsumer({ kind: "pixel-port", port: ch.port2, decoder: d.id }, [ch.port2]);
  return d;
}

async function start(m) {
  boot.downloaderStart = now();
  // A config field the consumer left out must not clobber the default with `undefined`.
  for (const [k, v] of Object.entries(m.config ?? {})) if (v !== undefined) cfg[k] = v;
  // Awaited before the first want and the dial, so a reopen's opening run asks nothing kept. cache-plan.md §11.6 item 3
  opened = cfg.cache ? openCache(cfg.cache, { quiet }).catch(() => null) : null;
  const count = !cfg.decode ? 0 : cfg.startOnNeed ? Math.min(1, cfg.decoders) : cfg.decoders;
  for (let i = 0; i < count; i++) decoders.push(spawn());
  const ready = decoders.map((d) => d.up);
  if (cfg.survival && cfg.survival !== true) Object.assign(deadlines, cfg.survival);
  quietMs = deadlines.stallMs;
  dialMs = deadlines.dialMs;
  if (cfg.fallback) failedHosts = readFailedHosts();
  cache = await opened;
  if (cache) toConsumer({ kind: "kept", indices: cache.kept() });
  // The decoders come up without the session URL, which arrives in `dial`; `decodersUp` gates
  // dispatch alone — docs/ARCHITECTURE.md §The downloader.
  if (cfg.want) setWant(cfg.want, cfg.decodeFirst);
  if (cfg.decode) await Promise.all(ready);
  boot.decodersReady = now();
  decodersUp = true;
  pump();
}

/** A restarted server pins a new certificate, which the transport file names. docs/ARCHITECTURE.md §An open page follows a server restart */
async function followTransportFile() {
  try {
    const r = await fetch(cfg.transportFile, { cache: "no-store", signal: AbortSignal.timeout(deadlines.dialMs) });
    if (!r.ok) return;
    const { wt_url, ws_url, cert_sha256 } = await r.json();
    dial = { url: wt_url ? keepExact(wt_url, dial.url) : dial.url, certHash: cert_sha256 ?? dial.certHash, wsUrl: keepExact(ws_url, dial.url) };
  } catch {
    /* unread, the pair stays: this dial fails as before and the next try reads again */
  }
}

/** `url` with `from`'s `exact=`: a transport file names the view alone, and every session of a paired view reads its exact file. */
function keepExact(url, from) {
  const exact = from.match(/[?&](exact=[^&#]*)/)?.[1];
  return url && exact ? `${url}${url.includes("?") ? "&" : "?"}${exact}` : url;
}

async function openSession(opening) {
  if (dialled && cfg.transportFile && !cfg.transportFileOnFailure) await followTransportFile();
  const first = !dialled;
  dialled = true;
  // The ring is sized by what can be between the wire and a decoder. docs/decode/README.md §The wire buffer ring
  const options = { wireBuffers: cfg.decoders * cfg.perDecoder + 2 };
  if (cfg.survival) options.dialMs = dialMs;
  if (cfg.readMin) options.readMin = cfg.readMin;
  if (opening) options[opening.order ? "want" : "fill"] = opening;
  if (dial.wsUrl) options.wsUrl = dial.wsUrl;
  boot.dial ??= now();
  const next = await dialEither(options, first).catch((e) => {
    if (e?.name === "DialTimeoutError") dialMs = Math.min(2 * dialMs, MAX_DIAL_MS);
    // Read during the wait before the next try, not ahead of it: the next dial takes whatever pair is in hand.
    if (cfg.transportFileOnFailure && cfg.transportFile) void followTransportFile();
    throw e;
  });
  boot.sessionOpen ??= now();
  if (cfg.fallback) toConsumer({ kind: "carrier", overWebSocket });
  if (closed) {
    next.close();
    throw new Error("closed by the consumer");
  }
  return next;
}

/** WebTransport, else the WebSocket when WebTransport never reached the server; only the page's first dial is remembered for the host. */
async function dialEither(options, first) {
  const host = new URL(dial.url).hostname;
  if (first && cfg.fallback) overWebSocket = Date.now() - ((await failedHosts).get(host) ?? -Infinity) < DAY_MS;
  const webTransport = cfg.transport ?? DEFAULT_TRANSPORT;
  const [primary, other] = overWebSocket ? [cfg.fallback, webTransport] : [webTransport, cfg.fallback];
  let next;
  try {
    next = await (await carrier(primary)).connect(dial.url, dial.certHash, options);
  } catch (e) {
    if (!cfg.fallback || !(overWebSocket || e?.unreached)) throw e;
    // Both failing is a server down: the first error stands and nothing is remembered.
    next = await (await carrier(other)).connect(dial.url, dial.certHash, options).catch(() => { throw e; });
    overWebSocket = !overWebSocket;
    if (first) void remember(host, overWebSocket);
  }
  if (first && overWebSocket) void probe(host, webTransport);
  return next;
}

/** One WebTransport dial beside the WebSocket session: if it reaches the server, the host is forgotten. docs/transport/evidence/websocket-fallback.md §Built */
async function probe(host, webTransport) {
  const reached = await (await carrier(webTransport)).connect(dial.url, dial.certHash, { dialMs }).catch(() => null);
  reached?.close();
  if (reached) await remember(host, false);
}

const DAY_MS = 86_400_000;
/** host → epoch ms its WebTransport dial failed; read at the start, so the first dial waits on nothing. */
let failedHosts = Promise.resolve(new Map());
const requested = (r) => new Promise((resolve, reject) => {
  r.onsuccess = () => resolve(r.result);
  r.onerror = () => reject(r.error);
});
/** IndexedDB, as a worker has no localStorage. */
async function hostsStore(mode) {
  const open = indexedDB.open("wt-pacs.over-websocket", 1);
  open.onupgradeneeded = () => open.result.createObjectStore("hosts");
  return (await requested(open)).transaction("hosts", mode).objectStore("hosts");
}
async function readFailedHosts() {
  try {
    const hosts = await hostsStore("readonly");
    const [keys, ats] = await Promise.all([requested(hosts.getAllKeys()), requested(hosts.getAll())]);
    return new Map(keys.map((k, i) => [k, ats[i]]));
  } catch {
    return new Map();
  }
}
async function remember(host, failed) {
  try {
    const hosts = await hostsStore("readwrite");
    await requested(failed ? hosts.put(Date.now(), host) : hosts.delete(host));
  } catch {
    /* unkept: the next page dials WebTransport first */
  }
}

function adopt(next) {
  session = next;
  dialMs = deadlines.dialMs;
  sessionBytes = 0;
  owedSince = performance.now();
  // A fill riding the dial goes on the wire with it, so its silence is watched from here.
  watch();
}

/** One dial at a time: a fill riding with the dial and a command behind it share the handshake. */
async function connect() {
  dialling ??= (async () => {
    // The range is known here, so it rides the session URL and is served behind the accept
    // rather than a round trip later. docs/ARCHITECTURE.md
    const run = !cfg.wantOnWire && nextRun();
    const opening = cfg.wantOnWire ? openingWant() : run && { ...run, ...fillHandlers(run.from, run.to) };
    adopt(await openSession(opening));
    if (opening?.order) wantSent.session = session;
    if (!opening) issueFill();
  })();
  try {
    await dialling;
  } finally {
    dialling = null;
  }
}

/** A first dial is tried as a re-dial is: Chromium fails a handshake on a dark path as it fails a refusal. docs/ARCHITECTURE.md §A dial that never settles */
async function firstDial() {
  for (let n = 1; ; n++) {
    try {
      return await connect();
    } catch (e) {
      if (!cfg.survival || closed || n >= deadlines.tries) throw e;
      await sleepUnlessNetwork(deadlines.redialMs);
      if (closed) throw e;
    }
  }
}

/** A command after a closure re-dials, and a dial that fails is a lost ask: docs/ARCHITECTURE.md §The downloader. */
async function live() {
  await resuming;
  if (session && !session.stats().closed) return session;
  if (session) sessionEnded(session);
  try {
    await connect();
  } catch (e) {
    throw new DialError(e);
  }
  return session;
}

class DialError extends Error {
  constructor(cause) {
    super(String(cause?.message ?? cause), { cause });
  }
}

// The page's own triggers — visibility, pageshow, freeze/resume — are forwarded by consumer.js.
addEventListener("online", networkChanged);
addEventListener("offline", () => {
  networkMoved = true;
  watch();
});
navigator.connection?.addEventListener?.("change", networkChanged);

onmessage = (e) => (e.data.kind === "link" ? ((consumer = e.data.port).onmessage = command) : command(e));

async function command(e) {
  const m = e.data;
  try {
    if (m.kind === "start") return void (await start(m));
    if (m.kind === "dial") {
      boot.dialReceived = now();
      dial = { url: m.url, certHash: m.certHash, wsUrl: keepExact(cfg.wsUrl, m.url) };
      await opened;
      await firstDial();
      serveWant();
      return void toConsumer({ kind: "started" });
    }
    if (m.kind === "exact") return void exactOn(m);
    if (m.kind === "ask" && exact && m.index >= exact.from) return void (await askExact(m.index));
    if (m.kind === "ask") {
      const s = await live();
      for (const i of wholeGroups([m.index])) askFor(s, i);
      return;
    }
    if (m.kind === "want") {
      // Set in its place among the acks, before any wait: set after a dial, it asks again what was acked meanwhile. docs/client/evidence/nearby-small-window.md
      setWant(m.indices, m.decodeFirst);
      await live();
      return void serveWant();
    }
    if (m.kind === "check") return void watch();
    if (m.kind === "telemetry") return void toConsumer({ kind: "telemetry", link: (await session?.link?.()) ?? null, arrivals: { ...arrivals, owed: [...records.values()].filter((r) => r.state === "wire").length }, mediaReads: session?.stats().mediaReads ?? null, boot: { ...boot }, resumedAt: [...resumedAt], recycledAt: [...recycledAt], sent: { ...sent } });
    // A decoded frame is forgotten only once the page has it, unless decoded again as its group's reference. docs/ARCHITECTURE.md §The downloader
    if (m.kind === "ack") return void (isReference(m.index) || records.delete(m.index));
    if (m.kind === "undelivered") {
      const d = decoders.find((x) => x.id === m.decoder);
      return void (d && replace(d, `a frame from decoder ${d.id} could not be read on the page`));
    }
    if (m.kind === "close") {
      closed = true;
      clearTimeout(stall);
      session?.close();
      // The decoders end with this worker; ending them here first can strand it. docs/ARCHITECTURE.md §Closing a client
      return void toConsumer({ kind: "closed" });
    }
  } catch (err) {
    const reason = String(err?.message ?? err);
    // Index -1 is the start failing; an ask or a want names its own frames.
    if (!["ask", "want"].includes(m.kind)) return void toConsumer({ kind: "failed", index: -1, reason });
    for (const index of m.indices ?? [m.index]) fail(index, reason, err instanceof DialError);
  }
}
