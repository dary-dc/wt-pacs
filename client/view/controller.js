/** The view's controller: the current frame, what it wants and in what order, and its paint. docs/adr/frame-path.md §3, *Built* */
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

/** What frame `c` of `n` wants, `c` first, at most `w`; in groups of `g`, whole groups, the last want's `wanted` groups kept a frame longer, the reader `toward` -1, 0 or +1: docs/client/evidence/what-a-view-asks-for.md, *M, the budget* */
export function wantFrom(c, n, fillMode, w = n, g = 1, wanted = new Set(), toward = 0) {
  if (!fillMode) return [c];
  if (g > 1 && w < n) {
    const kept = new Set(nearestGroups(c, n, w, g, wanted, toward).flatMap((j) => Array.from({ length: g }, (_, k) => j * g + k)));
    return wantFrom(c, n, true).filter((i) => kept.has(i));
  }
  const order = [c];
  for (let d = 1; order.length < Math.min(n, w); d++) for (const i of [c + d, c - d]) if (i >= 0 && i < n && order.length < w) order.push(i);
  return order;
}

/** The groups of `g` frames nearest frame `c`, as many as `w` frames hold and at least two; a `wanted` group ranks one frame nearer, so no one-frame step back and forth changes the set, and the neighbour the reader moves `toward` a group nearer; at equal rank the later. */
function nearestGroups(c, n, w, g, wanted, toward) {
  const ahead = Math.floor(c / g) + toward;
  const rank = (j) => Math.max(j * g - c, c - (j * g + g - 1), 0) - wanted.has(j) - g * (toward !== 0 && j === ahead);
  return [...Array(Math.ceil(n / g)).keys()].sort((a, b) => rank(a) - rank(b) || b - a).slice(0, Math.max(2, Math.floor(w / g)));
}

/**
 * Keep-ahead's want: every frame of `n` in whole groups of `g`, the reader moving `toward` ±1 its own group first, then
 * the groups ahead, then behind, each by distance; still, nearest first, a `wanted` group a frame nearer. `decode`, the
 * first frames of the order the store holds: as many groups as `w` frames hold, at least two. ask-model.md §12.1
 */
export function windowOrder(c, n, w, g, wanted = new Set(), toward = 0) {
  const own = Math.floor(c / g);
  const distance = (j) => Math.max(j * g - c, c - (j * g + g - 1), 0);
  const side = (j) => (j === own ? 0 : Math.sign(j - own) === toward ? 1 : 2);
  const rank = toward ? (j) => side(j) * n + distance(j) : (j) => distance(j) - wanted.has(j);
  const groups = [...Array(Math.ceil(n / g)).keys()].sort((a, b) => rank(a) - rank(b) || b - a);
  const order = groups.flatMap((j) => Array.from({ length: Math.min(g, n - j * g) }, (_, k) => j * g + k));
  const held = groups.slice(0, g > 1 ? Math.max(2, Math.floor(w / g)) : w);
  return { order, decode: held.reduce((sum, j) => sum + Math.min(g, n - j * g), 0) };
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
  /** The frames the store keeps, and the most the fill asks: a frame let go is read from the downloader's cache. */
  #window;
  /** Frames per group: a series in groups is held and let go a whole group at a time. */
  #group;
  /** The groups the last want named: wantFrom's `wanted`. */
  #wantedGroups = new Set();
  /** The last step's sign, and wantFrom's `toward`: that sign once two steps in a row agree, else 0, so a rock sets no direction. */
  #lastStep = 0;
  #toward = 0;
  /** Under a level series, its level: entry `i` is frame i's level picture, entry n + i its whole. client/README.md §Deliveries */
  #level;
  /** Whole frames received: under a level series, its level pictures not counted. */
  #wholes = 0;
  #fillMode;
  /** `?window=v0`, where the memory window holds less than the series: the want is the whole series, its first `decodeFirst` frames decoded. */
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

  /** `paint(frame, display, { read })` draws a held frame, and a null one as the cleared canvas; `emit(type, event)` tells the page; `size` is the canvas's CSS size and DPR; `budget` in frames. */
  constructor({ meta, fillMode, keepAhead = false, paint, emit, size, budget = memoryWindow(meta), retryMs = RETRY_MS }) {
    this.#retryMs = retryMs;
    this.#window = budget;
    this.#group = meta.lossy?.g > 1 ? meta.lossy.g : 1;
    this.store = new FrameStore({ arrived: (i, frame) => this.#arrived(i, frame), budget: this.#group > 1 ? Math.max(budget, 2 * this.#group) : budget, frames: meta.frameCount });
    this.#meta = meta;
    this.#n = meta.frameCount;
    this.#level = meta.resolutionPreview?.level ?? 0;
    this.#cutShift = cutShift(meta);
    this.#fillMode = fillMode;
    this.#keepAhead = keepAhead && fillMode && budget < this.#n;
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
    if (this.#fillMode && this.fillMs === null && have === this.#fillSize()) this.fillMs = now() - this.issuedAt;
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
    const sign = Math.sign((i + n) % n - this.current);
    if (sign) [this.#toward, this.#lastStep] = [sign === this.#lastStep ? sign : 0, sign];
    this.current = (i + n) % n;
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
    this.#wantedGroups = new Set(order.slice(0, decode).map((i) => Math.floor(i / this.#group)));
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

  #parts() {
    if (this.#keepAhead) return windowOrder(this.current, this.#n, this.#window, this.#group, this.#wantedGroups, this.#toward);
    const order = wantFrom(this.current, this.#n, this.#fillMode, this.#window, this.#group, this.#wantedGroups, this.#toward);
    return { order, decode: order.length };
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
    if (!this.#fillMode) return this.#wholes;
    return this.want().slice(0, this.decodeFirst).filter((k) => k === this.#whole(k % this.#n) && this.store.has(k)).length;
  }

  #fillSize() {
    if (this.#keepAhead) return this.#parts().decode;
    return wantFrom(this.current, this.#n, true, this.#window, this.#group, this.#wantedGroups, this.#toward).length;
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
    const next = owed(this.current) ? this.current : order.slice(0, decode).find(owed);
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
      failed = err.message;
    }
    this.#fetching.delete(i);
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
    if (!slice.waiting) this.#emit("failed", { scope: "frame", i, reason: `lossless: ${reason}; asked again` });
    slice.waiting = true;
    if (i === this.current) this.#emit("waiting", { i });
    setTimeout(() => this.#askExactAhead(), this.#retryMs);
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

  /** A frame whose check read false: counted, withheld for the session, never painted nor asked again. */
  #failedCheck(k, f) {
    this.#count(f.info);
    f.ack?.();
    this.#failedChecks.add(k);
    this.store.withhold(k, f.info.reason);
    this.#emit("failed", { scope: "frame", i: k % this.#n, reason: `not exact: ${f.info.reason}, not shown` });
    if (k % this.#n === this.current) this.repaint();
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
