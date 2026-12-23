/** The view's controller: the current frame, what it wants and in what order, and its paint. docs/client/evidence/frame-store-owner.md §3, *Built* */
import { now } from "./clock.js";
import { FrameStore } from "./store.js";
import { CUT_DEPTH, cutShift } from "../decode/depth-cut.js";

/** Decoded frames a tab holds by default, in bytes. docs/client/evidence/what-a-view-asks-for.md, *M, the budget* */
const VIEW_MEMORY = 256 * 2 ** 20;
/** ms before a lost ask, a view frame's or an exact one, is asked again while wanted; a refusal or a failed check never is. docs/client/design.md §Decided */
const RETRY_MS = 1000;
export const FIT = { fit: true, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false };

export const asPainted = (info) => ({ pixels: info.pixels, width: info.width, height: info.height, bits: info.bits, components: info.components, signed: info.signed, cutShift: info.cutShift });

/** A decoded frame's kind, for its decode time: the AV1 view's, a resolution preview's level picture, or an exact series' whole frame. */
const kindOf = (route) => (route?.startsWith("av1") ? "view" : route === "htj2k-level" ? "level" : "exact");

/** What the developer overlay shows of a painted frame: its decode route and why WebCodecs refused it, the bytes that crossed the link, its decode time. */
const about = ({ route, refusal, wireBytes, stamps }) => ({ route, refusal, wireBytes, decodeMs: stamps?.decodeEnd && stamps.decodeEnd - stamps.decodeStart });

export function samplesOf(info) {
  const { bits, components, signed } = info;
  const View = components === 3 || bits <= 8 ? (signed ? Int8Array : Uint8Array) : signed ? Int16Array : Uint16Array;
  return new View(info.pixels);
}

/** Groups ahead of the reader for each one behind, once the reader has a direction. docs/adr/asking-policy.md §4 */
const AHEAD_PER_BEHIND = 3;

/**
 * The one order every preset cuts: frame `c` of `n` first, then its group of `g`, then the groups nearest first on each
 * side. Still, the two sides in turn, the later first, a `held` group a frame nearer. With a direction `toward` ±1, the
 * `held` groups first, then AHEAD_PER_BEHIND ahead for each one behind, a side that ends giving its share to the other.
 * docs/client/evidence/ask-model.md §1, §3.1, §4 (hold)
 */
export function wantOrder(c, n, g = 1, toward = 0, held = new Set()) {
  const own = Math.floor(c / g);
  const distance = (j) => Math.max(j * g - c, c - (j * g + g - 1), 0);
  const others = [...Array(Math.ceil(n / g)).keys()].filter((j) => j !== own);
  const frames = (j) => Array.from({ length: Math.min(g, n - j * g) }, (_, k) => j * g + k).filter((i) => i !== c);
  if (toward === 0) {
    const nearer = (j) => distance(j) - held.has(j);
    return [c, ...[own, ...others.sort((a, b) => nearer(a) - nearer(b) || b - a)].flatMap(frames)];
  }
  const nearest = (a, b) => distance(a) - distance(b);
  const isBehind = (j) => Math.sign(j - own) === -toward;
  const groups = others.filter((j) => held.has(j)).sort(nearest);
  const ahead = others.filter((j) => !held.has(j) && !isBehind(j)).sort(nearest);
  const behind = others.filter((j) => !held.has(j) && isBehind(j)).sort(nearest);
  // A window of w groups, the reader's own counted, holds (w + 1) / (AHEAD_PER_BEHIND + 1) behind, rounded down: one from three.
  const owedBehind = (w) => Math.floor((w + 1) / (AHEAD_PER_BEHIND + 1));
  let back = groups.filter(isBehind).length;
  while (ahead.length || behind.length) {
    const takeBehind = !ahead.length || (behind.length && back < owedBehind(groups.length + 2));
    groups.push(takeBehind ? (back++, behind.shift()) : ahead.shift());
  }
  return [c, ...[own, ...groups].flatMap(frames)];
}

/** How many of the order's first frames are decoded: `d`; past one frame, whole groups of `g`, as many as `d` frames fill and at least two. */
export function decodedCount(order, d, g) {
  if (g === 1 || d === 1) return Math.min(d, order.length);
  const most = Math.max(2, Math.floor(d / g));
  const groups = new Set();
  const past = order.findIndex((i) => groups.add(Math.floor(i / g)).size > most);
  return past < 0 ? order.length : past;
}

/** The want the page dials with, frame 0's under preset `{ decode, keepMs }` and memory window `w`; none where a keep part shapes it. */
export function openingWant(n, { decode, keepMs }, w, g = 1) {
  if (keepMs > 0) return undefined;
  const order = wantOrder(0, n, g);
  return order.slice(0, decodedCount(order, Math.min(decode, w), g));
}

/** The memory window a view holds by default, in frames: the series' whole decoded frames that fit in 256 MiB; a sample is one byte at 8 bits or in colour, else two. */
export function memoryWindow({ width, height, channels = 1, bitsStored }) {
  const sample = channels === 3 || bitsStored <= 8 ? 1 : 2;
  const w = Math.floor(VIEW_MEMORY / (width * height * channels * sample));
  // Metadata without the frame's size bounds nothing.
  return Number.isNaN(w) ? Infinity : w;
}

export class Controller {
  /** Set once connected: what the controller asks of the downloader through. */
  client = null;
  current = 0;
  received = 0;
  seen = { exact: 0, inexact: 0, unchecked: 0, routes: {} };
  issuedAt = 0;
  fillMs = null;
  firstShownMs = null;
  /** ms from the dial's issue: every slice first viewable, by any picture; every slice exact, by a frame whose digest matched. */
  allViewableMs = null;
  allExactMs = null;
  #viewable = new Set();
  #exactOnce = new Set();
  paints = 0;
  lastPaint = null;
  #meta;
  #n;
  /** Frames per group: a series in groups is held and let go a whole group at a time. */
  #group;
  /** The groups the last want decoded: wantOrder's `held`. */
  #heldGroups = new Set();
  /** The last step's sign; wantOrder's `toward`, set once two steps in a row agree and kept through a stop or a turn of one step. */
  #lastStep = 0;
  #toward = 0;
  /** The last step was one frame against the one before: the want keeps first the groups it holds, so a rock fetches nothing twice; a jump does not. */
  #turned = true;
  /** Under a level series, its level: entry `i` is frame i's level picture, entry n + i its whole. client/README.md §Deliveries */
  #level;
  /** Whole frames received: under a level series, its level pictures not counted. */
  #wholes = 0;
  #oneFrame;
  /** Frames of the order decoded and held: the preset's, at most the memory window. */
  #decode;
  /** A keep part, where the memory window holds less than the series: the want is the whole order, its first `decodeFirst` frames decoded. ask-model.md §14.2 */
  #keepAhead;
  decodeFirst = Infinity;
  #emit;
  #voi = null;
  #invert = false;
  #pose = FIT;
  #painting = null;
  /** Set before the paint loop starts, cleared as it ends: the loop can end before its promise is stored. */
  #looping = false;
  #dirty = false;
  /** Under an optimal-quality series, the client of its exact series. */
  exactClient = null;
  /** The slices asked exact, each `{ failed?, waiting? }`: once its exact frame is checked, its only picture. client/README.md §Optimal quality, exact on request */
  #asked = new Map();
  /** The exact series' frames: only these may be labelled lossless. */
  #exactFrames = new WeakSet();
  /** Slices whose exact frame is being asked, a lost ask's wait included. */
  #fetching = new Set();
  /** Lab key `pause`: the view's downloader told while an exact frame is owed. docs/design/exact-behind-fill.md §5 */
  pauseForExact = false;
  /** Lab key `stopOnLeave`: an exact frame is asked only while its slice is shown, its ask cancelled when the reader leaves. */
  stopOnLeave = false;
  #paused = false;
  /** The last slice asked unpressed, under the hand or ahead: while it is in flight, only a press joins it. No ask can be withdrawn. */
  #askedAhead = null;
  #retryMs;
  #cutShift;
  /** Frames withheld because their check read false: never painted, on any delivery. docs/client/design.md §Rules */
  #failedChecks = new Set();
  /** Set while a want is due again for frames lost with the connection. */
  #rewant = null;
  /** The telemetry's sums: [ms, frames] each, decode by kind; frames the downloader read from its cache. */
  #times = { wire: [0, 0], paint: [0, 0], view: [0, 0], level: [0, 0], exact: [0, 0] };
  #fromCache = 0;

  /** `paint(frame, display, { read })` draws a held frame, and a null one as the cleared canvas; `emit(type, event)` tells the page; `size` is the canvas's CSS size and DPR; `budget` in frames; `decode`, `keepMs`: view/presets.js. */
  constructor({ meta, decode, keepMs = 0, paint, emit, size, budget = memoryWindow(meta), retryMs = RETRY_MS }) {
    this.#retryMs = retryMs;
    this.#group = meta.lossy?.g > 1 ? meta.lossy.g : 1;
    this.store = new FrameStore({ arrived: (i, frame) => this.#arrived(i, frame), budget: this.#group > 1 ? Math.max(budget, 2 * this.#group) : budget, frames: meta.frameCount });
    this.#meta = meta;
    this.#n = meta.frameCount;
    this.#level = meta.resolutionPreview?.level ?? 0;
    this.#cutShift = cutShift(meta);
    this.#oneFrame = decode === 1;
    this.#decode = Math.min(decode, budget);
    this.#keepAhead = keepMs > 0 && budget < this.#n;
    this.paint = paint;
    this.#emit = emit;
    this.size = size;
  }

  /** `f.ack`, when the consumer leaves the ack to the store. */
  take(f) {
    if (this.#cutShift && f.info.bits !== CUT_DEPTH) {
      f.ack?.();
      return this.refused(f.frameIndex, `a depth cut's frame decoded at ${f.info.bits} bits, not ${CUT_DEPTH}`);
    }
    const k = f.frameIndex;
    const i = k % this.#n;
    if (this.#failedChecks.has(k)) return void (this.#count(f.info), f.ack?.());
    if (this.store.exactSlices.has(k)) return void (this.#count(f.info), f.ack?.());
    if (f.info.exact === false) return this.#failedCheck(k, f);
    const whole = this.#whole(i);
    // Decided before the put, which trims the store to its budget: a late level picture would evict a whole.
    if (k !== whole && this.store.has(whole)) return void (this.#count(f.info), f.ack?.());
    if (k === whole && k !== i) this.store.drop(i);
    const info = this.#cutShift ? { ...f.info, cutShift: this.#cutShift } : f.info;
    this.store.put(k, { info, arrived: now() }, f.ack);
  }

  #arrived(k, { info }) {
    const i = k % this.#n;
    if (k === this.#whole(i)) this.#wholes += 1;
    this.#count(info);
    this.#delivered(i, info.exact === true);
    const have = this.#have();
    if (!this.#oneFrame && this.fillMs === null && have === this.#fillSize()) this.fillMs = now() - this.issuedAt;
    if (i === this.current) this.repaint();
    this.#emit("progress", { have, total: this.#fillSize(), seen: this.seen, fillMs: this.fillMs, at: now() });
  }

  /** Slice `i` has a picture, exact or not: the delivery's clock. */
  #delivered(i, exact) {
    this.#viewable.add(i);
    if (exact) this.#exactOnce.add(i);
    const at = now() - this.issuedAt;
    if (this.allViewableMs === null && this.#viewable.size === this.#n) this.allViewableMs = at;
    if (this.allExactMs === null && this.#exactOnce.size === this.#n) this.allExactMs = at;
  }

  /** A frame decoded and delivered, stored or not: the status line's and the telemetry's counts. */
  #count(info) {
    this.received += 1;
    const e = info.exact;
    this.seen[e === true ? "exact" : e === false ? "inexact" : "unchecked"]++;
    if (info.route) this.seen.routes[info.route] = (this.seen.routes[info.route] ?? 0) + 1;
    const s = info.stamps ?? {};
    if (s.cacheRead) this.#fromCache += 1;
    else if (s.wireMs !== undefined) this.#time("wire", s.wireMs);
    this.#timeDecode(info);
  }

  #timeDecode({ route, stamps }) {
    if (stamps?.decodeEnd) this.#time(kindOf(route), stamps.decodeEnd - stamps.decodeStart);
  }

  /** The frame's display: its own rescale and window where the metadata varies them, the user's window over both. */
  display(i, info) {
    const meta = this.#meta;
    const per = meta.perFrame ?? {};
    const rescale = per.rescale?.[i] ?? meta.rescale ?? { slope: 1, intercept: 0 };
    const w = per.window?.[i] ?? meta.window;
    let voi = this.#voi ?? (w && { center: w.center[0], width: w.width[0], function: w.function ?? "LINEAR" });
    if (!voi) {
      // No window in the metadata: the frame's decoded range, at full depth, through its rescale.
      const full = 2 ** (info.cutShift ?? 0);
      const lo = info.min * full * rescale.slope + rescale.intercept;
      const hi = info.max * full * rescale.slope + rescale.intercept;
      voi = { center: (lo + hi) / 2, width: Math.max(1, Math.abs(hi - lo) + 1), function: "LINEAR" };
    }
    const photometric = meta.photometric ?? (info.components === 3 ? "RGB" : "MONOCHROME2");
    return { photometric, rescale, voi, invert: this.#invert, view: this.#pose };
  }

  /** Paints the current frame, coalescing requests: at most one paint in flight and one waiting. */
  repaint() {
    this.#dirty = true;
    if (this.#looping) return this.#painting;
    this.#looping = true;
    this.#painting = (async () => {
      while (this.#dirty) {
        this.#dirty = false;
        const i = this.current;
        const f = this.#shownFrame(i);
        const withheld = this.store.withheld.get(i);
        if (!f && withheld === undefined) continue;
        try {
          if (!f) {
            this.lastPaint = await this.paint(null);
            this.#emit("withheld", { i, reason: withheld, ...(this.#failedChecks.has(i) && { exact: false }) });
            continue;
          }
          const d = this.display(i, f.info);
          this.lastPaint = await this.paint(f, d);
          const drawn = this.lastPaint?.drawn ?? now();
          f.painted ??= drawn;
          this.paints += 1;
          if (this.lastPaint?.ms !== undefined) this.#time("paint", this.lastPaint.ms);
          const level = f.info.route === "htj2k-level" ? this.#level : undefined;
          if (this.firstShownMs === null && (f.info.exact === true || level)) this.firstShownMs = drawn - this.issuedAt;
          this.#emit("shown", { i, exact: f.info.exact, reason: f.info.reason, level, window: d.voi, drawnMs: drawn - this.issuedAt, firstShownMs: this.firstShownMs, quality: this.quality(i, f), about: about(f.info) });
        } catch (e) {
          this.#emit("failed", { scope: "worker", reason: `paint: ${e.message}` });
        }
      }
      this.#looping = false;
    })();
    return this.#painting;
  }

  /** A step: its frame painted from here, or wanted first, ahead of the fill. */
  show(i) {
    const n = this.#n;
    const step = (i + n) % n - this.current;
    const sign = Math.sign(step);
    if (sign) {
      const against = sign !== this.#lastStep;
      this.#turned = against && Math.abs(step) === 1;
      if (!against) this.#toward = sign;
      this.#lastStep = sign;
    }
    const left = this.current;
    this.current = (i + n) % n;
    if (this.stopOnLeave && left !== this.current && this.#fetching.has(left)) this.exactClient.cancel(left);
    this.store.near = this.current;
    this.store.want(this.want(), this.decodeFirst);
    if (this.#asked.size) this.#askExactAhead();
    if (this.#paintable(this.current)) return this.repaint();
    if (this.#asked.get(this.current)?.waiting) this.#emit("waiting", { i: this.current });
    const c = this.current;
    return this.#level ? Promise.race([this.store.arrival(c), this.store.arrival(this.#whole(c))]) : this.store.arrival(c);
  }

  /** The want stops at the window: a frame let go is asked again, and the downloader reads it from its cache. */
  want() {
    const { order, decode } = this.#parts();
    this.#heldGroups = new Set(order.slice(0, decode).map((i) => Math.floor(i / this.#group)));
    if (!this.#level) {
      this.decodeFirst = decode;
      return order;
    }
    const levels = order.filter((i) => !this.store.has(this.#whole(i)));
    this.decodeFirst = levels.length + order.length;
    return [...levels, ...order.map((i) => this.#whole(i))];
  }

  /** The store's key for frame `i`'s whole frame. */
  #whole(i) {
    return this.#level ? this.#n + i : i;
  }

  /** The one order, and how many of it are decoded: all of it sent under a keep part, else the decoded part alone. */
  #parts() {
    const order = wantOrder(this.current, this.#n, this.#group, this.#toward, this.#turned ? this.#heldGroups : new Set());
    const decode = decodedCount(order, this.#decode, this.#group);
    return { order: this.#keepAhead ? order : order.slice(0, decode), decode };
  }

  #time(kind, ms) {
    this.#times[kind][0] += ms;
    this.#times[kind][1] += 1;
  }

  /** The telemetry: the window, the frames decoded in a row ahead of the reader and behind, in the reading direction, the cache, mean times in ms, the delivery's clock, the link's counters. */
  async telemetry() {
    const { link, arrivals, cached } = await this.client.telemetry();
    const step = this.#lastStep || 1;
    const held = (i) => i >= 0 && i < this.#n && (this.store.has(i) || this.store.has(this.#whole(i)));
    const inARow = (by) => {
      let k = 0;
      while (held(this.current + by * (k + 1))) k += 1;
      return k;
    };
    const mean = ([ms, frames]) => (frames ? ms / frames : null);
    return {
      at: now(), have: this.#have(), total: this.#fillSize(), decodedAhead: inARow(step), decodedBehind: inARow(-step), cached, fromCache: this.#fromCache,
      wireMs: mean(this.#times.wire), paintMs: mean(this.#times.paint), link, arrivals,
      decodeMs: { view: mean(this.#times.view), level: mean(this.#times.level), exact: mean(this.#times.exact) },
      allViewableMs: this.allViewableMs, allExactMs: this.allExactMs,
    };
  }

  /**
   * `?strip=1`'s cells, frame i's at i: 3 decoded and held, 2 kept coded on the device, 1 asked and not here, 0 not asked;
   * each the readiest that is true. And the frame the reader is on. client/README.md §The viewer, *`?strip=1`*
   */
  strip() {
    const states = new Uint8Array(this.#n);
    for (const k of this.store.owed) states[k % this.#n] = 1;
    for (const k of this.client?.kept ?? []) states[k % this.#n] = 2;
    for (const k of this.store.keys()) states[k % this.#n] = 3;
    // An array, not a typed one: what reaches the page carries no buffer, as the viewer check holds.
    return { states: [...states], current: this.current };
  }

  /** The fill's frames here: the window's held. */
  #have() {
    if (this.#oneFrame) return this.#wholes;
    return this.want().slice(0, this.decodeFirst).filter((k) => k === this.#whole(k % this.#n) && this.store.has(k)).length;
  }

  #fillSize() {
    return this.#parts().decode;
  }

  /** Held, or withheld and so painted as nothing. */
  #paintable(i) {
    return this.store.has(i) || this.store.has(this.#whole(i)) || this.store.withheld.has(i);
  }

  #shownFrame(i) {
    return this.store.get(this.#whole(i)) || this.store.get(i);
  }

  /**
   * The label of frame `f` painted at `i`, null for a series that is not optimal quality. Clinical invariant: `lossless` only for
   * the exact series' frame whose digest matched. client/README.md §Optimal quality, exact on request
   */
  quality(i, f) {
    if (!this.#meta.lossy) return null;
    if (this.#exactFrames.has(f) && f.info.exact === true) return "lossless";
    const slice = this.#asked.get(i);
    if (slice?.failed) return "failed";
    if (slice?.waiting) return "waiting";
    return slice ? "asking" : "optimal";
  }

  /** The current slice asked exact: from its first checked exact frame on, the only picture it has. A failed one is asked again. */
  async showExact() {
    const i = this.current;
    const slice = this.#asked.get(i);
    if (!this.exactClient || (slice && !slice.failed)) return;
    this.#asked.set(i, {});
    this.repaint();
    return this.#fetchExact(i);
  }

  /** One unpressed ask at a time, the exact series having one decoder: the slice under the hand, else the nearest in the want's decoded part. */
  #askExactAhead() {
    if (!this.exactClient || this.#fetching.has(this.#askedAhead)) return;
    const owed = (i) => this.#asked.has(i) && !this.#asked.get(i).failed && !this.#fetching.has(i) && !this.#exactFrames.has(this.store.get(i));
    const { order, decode } = this.#parts();
    const next = owed(this.current) ? this.current : this.stopOnLeave ? undefined : order.slice(0, decode).find(owed);
    if (next === undefined) return;
    this.#askedAhead = next;
    this.#fetchExact(next);
  }

  /**
   * Slice `i`'s exact frame: checked, it takes the slice's place in the store; refused or failing its check, the slice is
   * failed and its view wanted again. A lost ask waits instead, asked again while near.
   */
  async #fetchExact(i) {
    const slice = this.#asked.get(i);
    this.#fetching.add(i);
    this.#pauseFill();
    let failed;
    try {
      const { info } = await this.exactClient.requestFrame(i);
      this.#timeDecode(info);
      if (info.exact !== true) failed = info.exact === false ? `not exact: ${info.reason}` : "the exact series has no digest for this frame";
      else if (this.#asked.get(i) === slice) {
        this.#hold(i, { info, arrived: now() });
        this.#delivered(i, true);
      }
    } catch (err) {
      if (err.lost === true) return this.#wait(i, slice, err.message);
      if (err.cancelled === true) return this.#left(i);
      failed = err.message;
    }
    this.#fetching.delete(i);
    this.#pauseFill();
    if (this.#askedAhead === i) this.#askedAhead = null;
    delete slice.waiting;
    if (failed && this.#asked.get(i) === slice) {
      slice.failed = failed;
      this.store.exactSlices.delete(i);
      this.#emit("failed", { scope: "frame", i, reason: `lossless: ${failed}` });
      this.store.want(this.want(), this.decodeFirst);
    }
    this.#askExactAhead();
    if (i === this.current) return this.repaint();
  }

  /** A slice asked exact, its ask lost: the last picture stays, the slice named not ready, asked again after a pause if still near. */
  #wait(i, slice, reason) {
    this.#fetching.delete(i);
    this.#pauseFill();
    if (!slice.waiting) this.#emit("failed", { scope: "frame", i, reason: `lossless: ${reason}; asked again` });
    slice.waiting = true;
    if (i === this.current) this.#emit("waiting", { i });
    setTimeout(() => this.#askExactAhead(), this.#retryMs);
  }

  /** A slice left while its exact frame was owed: still asked, so asked again when shown. */
  #left(i) {
    this.#fetching.delete(i);
    this.#pauseFill();
    if (this.#askedAhead === i) this.#askedAhead = null;
  }

  #pauseFill() {
    const on = this.#fetching.size > 0;
    if (!this.pauseForExact || on === this.#paused) return;
    this.#paused = on;
    this.client?.pause(on);
  }

  #hold(i, frame) {
    this.#exactFrames.add(frame);
    this.store.exactSlices.add(i);
    this.store.hold(i, frame);
  }

  /** A frame the downloader could not deliver, withheld for the session, but a `lost` one owed again, wanted after a pause; index -1 is the series. */
  refused(i, reason, lost = false) {
    if (i < 0) return this.#emit("failed", { scope: "series", reason });
    if (lost) {
      this.store.lost(i);
      if (this.#rewant) return;
      this.#emit("failed", { scope: "frame", i, reason: `${reason}; asked again` });
      this.#rewant = setTimeout(() => ((this.#rewant = null), this.store.want(this.want(), this.decodeFirst)), this.#retryMs);
      return;
    }
    this.store.withhold(i, reason);
    this.#emit("failed", { scope: "frame", i: i % this.#n, reason });
    if (i % this.#n === this.current) this.repaint();
  }

  /** A frame whose check read false: counted, withheld for the session with its slice's level picture, never painted nor asked again. */
  #failedCheck(k, f) {
    this.#count(f.info);
    f.ack?.();
    const i = k % this.#n;
    if (k !== i) this.store.drop(i);
    for (const j of new Set([k, i])) {
      this.#failedChecks.add(j);
      this.store.withhold(j, f.info.reason);
    }
    this.#emit("failed", { scope: "frame", i, reason: `not exact: ${f.info.reason}, not shown` });
    if (i === this.current) this.repaint();
  }

  /** Any of `window` (null: the metadata's), `invert`, `pose`; the current frame painted again. */
  setDisplay(d) {
    if ("window" in d) this.#voi = d.window;
    if ("invert" in d) this.#invert = d.invert;
    if ("pose" in d) this.#pose = d.pose;
    return this.repaint();
  }

  resize(size) {
    this.size = size;
    return this.repaint();
  }

  /** The current frame's sample under CSS pixel (x, y) of the canvas, stored and through its rescale; null off the image. */
  async valueAt(x, y) {
    const i = this.current;
    const f = this.#shownFrame(i);
    if (!f) return null;
    const [{ toSource }, { rescale }] = await Promise.all([import("../paint/reference.js"), import("../paint/voi.js")]);
    const { width, height, dpr } = this.size;
    const p = toSource(f.info, this.#pose, Math.round(width * dpr), Math.round(height * dpr), dpr)(Math.floor(x * dpr), Math.floor(y * dpr));
    if (!p) return null;
    const { width: w, height: h, components } = f.info;
    const [col, row] = [Math.min(w - 1, Math.floor(p[0])), Math.min(h - 1, Math.floor(p[1]))];
    const full = 2 ** (f.info.cutShift ?? 0);
    const stored = [...samplesOf(f.info).subarray((row * w + col) * components, (row * w + col + 1) * components)].map((s) => s * full);
    const { slope, intercept } = rescale(this.display(i, f.info).rescale);
    return { i, x: col, y: row, stored, modality: stored.map((s) => s * slope + intercept) };
  }

  /** Each frame here, its digest taken where it is held, for a lab harness; `flip`, one sample bit flipped first. lab/viewer/levers.js */
  async ledger({ flip = false } = {}) {
    const { sha256Hex } = await import("../decode/wasm-glue.js");
    const frames = [];
    let boot;
    for (const i of this.store.keys()) {
      const { info, arrived, painted } = this.store.get(i);
      boot ??= info.stamps?.boot;
      const samples = new Uint8Array(info.pixels).slice();
      if (flip) samples[samples.length >> 1] ^= 1;
      frames.push({ i, page: arrived, lastByte: info.stamps?.lastByte, decoded: info.stamps?.decodeEnd, mediaReads: info.stamps?.mediaReads, exact: info.exact, route: info.route, painted, sha: await sha256Hex(samples) });
    }
    return { frames, firstShownMs: this.firstShownMs, fillMs: this.fillMs, stats: this.client.stats(), boot };
  }
}
