/** The view's controller: the current frame, what it wants and in what order, and its paint. docs/adr/frame-path.md §3, *Built* */
import { now } from "./clock.js";
import { FrameStore } from "./store.js";
import { CUT_DEPTH, cutShift } from "../decode/depth-cut.js";

/** Decoded frames a tab holds by default, in bytes. docs/client/evidence/what-a-view-asks-for.md, *M, the budget* */
const VIEW_MEMORY = 256 * 2 ** 20;
/** ms before the one re-ask of a lost exact ask; a refusal or a failed check is never asked again. docs/client/design.md §Decided */
const EXACT_RETRY_MS = 1000;
/** `?scroll=`'s modes: what is painted when the hand outruns the frames. docs/queue/SCROLL-FEEL.md */
export const SCROLLS = ["newest", "every", "close", "nearest"];
/** ms without a hand move after which `close` paints the frame under the hand at once. */
const STOP_MS = 100;
export const FIT = { fit: true, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false };

export const asPainted = (info) => ({ pixels: info.pixels, width: info.width, height: info.height, bits: info.bits, components: info.components, signed: info.signed, cutShift: info.cutShift });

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
  /** Under an optimal-quality series, the client of its exact series; `#exact`, the one frame asked exact, `{ i, frame?, failed? }`. */
  exactClient = null;
  #exact = null;
  #exactAsks = new Map();
  #exactRetryMs;
  #cutShift;
  /** Nothing is painted, so nothing labelled, before it settles: under an optimal-quality series, the pair's check. */
  #paintAfter;
  /** Frames lost once and asked once more: lost again, they are withheld. */
  #lostOnce = new Set();
  /** `?metrics=1`'s sums: [ms, frames] each; frames the downloader read from its cache. */
  #times = { wire: [0, 0], decode: [0, 0], paint: [0, 0] };
  #fromCache = 0;
  #scroll;
  /** ms the picture may trail the hand under `close`. */
  #lag;
  /** The frame index last painted, and when; `#pace`, ms between steps painted while behind the hand. */
  #painted = null;
  #paintedAt = 0;
  #pace = 1000 / 60;
  #handAt = 0;
  #stop = null;
  /** Each hand move and each paint, `{ t, hand, painted? }`: the check reads it. */
  scrollLog = [];

  /** `paint(frame, display, { read })` draws a held frame, and a null one as the cleared canvas; `emit(type, event)` tells the page; `size` is the canvas's CSS size and DPR; `budget` in frames. */
  constructor({ meta, fillMode, keepAhead = false, paint, emit, size, budget = memoryWindow(meta), paintAfter = null, exactRetryMs = EXACT_RETRY_MS, scroll = "newest", lag = 150 }) {
    this.#scroll = scroll;
    this.#lag = lag;
    this.#paintAfter = paintAfter;
    this.#exactRetryMs = exactRetryMs;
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
    const have = this.#have();
    if (this.#fillMode && this.fillMs === null && have === this.#fillSize()) this.fillMs = now() - this.issuedAt;
    if (i === this.#target()) this.repaint();
    this.#emit("progress", { have, total: this.#fillSize(), seen: this.seen, fillMs: this.fillMs, at: now() });
  }

  /** A frame decoded and delivered, stored or not: the status line's and `?metrics=1`'s counts. */
  #count(info) {
    this.received += 1;
    const e = info.exact;
    this.seen[e === true ? "exact" : e === false ? "inexact" : "unchecked"]++;
    if (info.route) this.seen.routes[info.route] = (this.seen.routes[info.route] ?? 0) + 1;
    const s = info.stamps ?? {};
    if (s.cacheRead) this.#fromCache += 1;
    else if (s.wireMs !== undefined) this.#time("wire", s.wireMs);
    if (s.decodeEnd) this.#time("decode", s.decodeEnd - s.decodeStart);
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
      if (this.#paintAfter) await this.#paintAfter;
      this.#paintAfter = null;
      while (this.#dirty) {
        this.#dirty = false;
        const i = this.#target();
        const f = this.#shownFrame(i);
        const withheld = this.store.withheld.get(i);
        if (!f && withheld === undefined) continue;
        try {
          if (!f) {
            this.lastPaint = await this.paint(null);
            this.#stepped(i, now());
            this.#emit("withheld", { i, reason: withheld });
            continue;
          }
          const d = this.display(i, f.info);
          this.lastPaint = await this.paint(f, d);
          const drawn = this.lastPaint?.drawn ?? now();
          f.painted ??= drawn;
          this.paints += 1;
          this.#stepped(i, drawn);
          if (this.lastPaint?.ms !== undefined) this.#time("paint", this.lastPaint.ms);
          const level = f.info.route === "htj2k-level" ? this.#level : undefined;
          if (this.firstShownMs === null && (f.info.exact === true || level)) this.firstShownMs = drawn - this.issuedAt;
          this.#emit("shown", { i, exact: f.info.exact, reason: f.info.reason, level, window: d.voi, firstShownMs: this.firstShownMs, quality: this.quality(i, f), about: about(f.info) });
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
    if (this.#exact?.i !== this.current) this.#exact = null;
    this.store.near = this.current;
    this.store.want(this.want(), this.decodeFirst);
    this.#handAt = now();
    this.scrollLog.push({ t: this.#handAt, hand: this.current });
    if (this.#scroll === "close") {
      clearTimeout(this.#stop);
      this.#stop = setTimeout(() => this.#target() !== this.#painted && this.#paintable(this.#target()) && this.repaint(), STOP_MS);
    }
    if (this.#paintable(this.#target())) return this.repaint();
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

  /** The frame to paint now, by `?scroll=`: the hand's (`newest`), the next on the path to it, or the held one nearest it. */
  #target() {
    const h = this.current;
    const p = this.#painted;
    if (this.#scroll === "newest" || p === null || p === h) return h;
    if (this.#scroll === "nearest") return this.#nearest(h, p);
    if (this.#scroll === "close" && now() - this.#handAt >= STOP_MS) return h;
    const d = Math.abs(h - p);
    return p + Math.sign(h - p) * Math.min(d, this.#stride(d));
  }

  /** Under `close`, slices skipped evenly so that the `d` left take no longer than the lag at the measured pace; 1 is every slice. */
  #stride(d) {
    return this.#scroll === "close" ? Math.max(1, Math.ceil((d * this.#pace) / this.#lag)) : 1;
  }

  /** The held frame nearest the hand `h`, at equal distance the one on the painted `p`'s side. */
  #nearest(h, p) {
    let best = p;
    for (const k of this.store.keys()) {
      const i = k % this.#n;
      const closer = Math.abs(i - h) - Math.abs(best - h) || Math.abs(i - p) - Math.abs(best - p);
      if (closer < 0) best = i;
    }
    return this.#paintable(h) ? h : best;
  }

  /** A paint of frame `i` at `t`: logged, its step's time folded into the pace, and the next step on the path painted if held. */
  #stepped(i, t) {
    const behind = this.#painted !== null && this.#painted !== this.current;
    if (behind && i !== this.#painted) this.#pace = 0.8 * this.#pace + 0.2 * (t - this.#paintedAt);
    [this.#painted, this.#paintedAt] = [i, t];
    this.scrollLog.push({ t, hand: this.current, painted: i });
    if (i === this.current || this.#scroll === "newest") return;
    if (this.#scroll !== "nearest") this.store.want(this.want(), this.decodeFirst);
    if (this.#paintable(this.#target()) && this.#target() !== i) this.#dirty = true;
  }

  /** Under `every` and `close`, the path from the painted frame to the hand, at the stride, whole groups, ahead of the rest. */
  #path() {
    const p = this.#painted;
    const h = this.current;
    if (!["every", "close"].includes(this.#scroll) || p === null || p === h) return [];
    const d = Math.abs(h - p);
    const s = this.#stride(d);
    const steps = Array.from({ length: Math.ceil(d / s) }, (_, k) => p + Math.sign(h - p) * Math.min(d, (k + 1) * s));
    const g = this.#group;
    const groups = [...new Set(steps.map((i) => Math.floor(i / g)))];
    return groups.flatMap((j) => Array.from({ length: Math.min(g, this.#n - j * g) }, (_, k) => j * g + k));
  }

  #parts() {
    const path = this.#path();
    if (path.length) {
      const { order, decode } = this.#plainParts();
      const on = new Set(path);
      const rest = order.filter((i) => !on.has(i));
      if (this.#keepAhead) return { order: [...path, ...rest], decode: Math.max(decode, Math.min(path.length, this.#window)) };
      const kept = [...path, ...rest].slice(0, Math.max(this.#window, 1));
      return { order: kept, decode: kept.length };
    }
    return this.#plainParts();
  }

  #plainParts() {
    if (this.#keepAhead) return windowOrder(this.current, this.#n, this.#window, this.#group, this.#wantedGroups, this.#toward);
    const order = wantFrom(this.current, this.#n, this.#fillMode, this.#window, this.#group, this.#wantedGroups, this.#toward);
    return { order, decode: order.length };
  }

  #time(kind, ms) {
    this.#times[kind][0] += ms;
    this.#times[kind][1] += 1;
  }

  /** What `?metrics=1` shows: the window, the frames decoded ahead in the reading direction, the cache, mean times in ms, the link's counters. */
  async metrics() {
    const { link, arrivals, cached } = await this.client.metrics();
    const step = this.#lastStep || 1;
    const held = (i) => i >= 0 && i < this.#n && (this.store.has(i) || this.store.has(this.#whole(i)));
    let decodedAhead = 0;
    while (held(this.current + step * (decodedAhead + 1))) decodedAhead += 1;
    const mean = ([ms, frames]) => (frames ? ms / frames : null);
    return {
      at: now(), have: this.#have(), total: this.#fillSize(), decodedAhead, cached, fromCache: this.#fromCache,
      wireMs: mean(this.#times.wire), decodeMs: mean(this.#times.decode), paintMs: mean(this.#times.paint), link, arrivals,
    };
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

  /** The frame painted at `i`: its exact frame once that is here and checked, else the store's. */
  #shownFrame(i) {
    return (this.#exact?.i === i && this.#exact.frame) || this.store.get(this.#whole(i)) || this.store.get(i);
  }

  /**
   * The label of frame `f` painted at `i`, null for a series that is not optimal quality. Clinical invariant: `lossless` only for
   * the exact series' frame whose digest matched. client/README.md §Optimal quality, exact on request
   */
  quality(i, f) {
    if (!this.#meta.lossy) return null;
    const e = this.#exact?.i === i ? this.#exact : null;
    if (e?.frame === f && f.info.exact === true) return "lossless";
    if (e?.failed) return "failed";
    return e ? "asking" : "optimal";
  }

  /** The current frame from the exact series, painted in its place once checked; it stays until the reader leaves it. */
  async showExact() {
    const i = this.current;
    if (!this.exactClient || (this.#exact?.i === i && !this.#exact.failed)) return;
    const e = (this.#exact = { i });
    this.repaint();
    for (let again = true; ; again = false) {
      try {
        const { info } = await this.#askExact(i);
        if (info.exact === true) e.frame = { info, arrived: now() };
        else e.failed = info.exact === false ? `not exact: ${info.reason}` : "the exact series has no digest for this frame";
        break;
      } catch (err) {
        if (!again || err.lost !== true) {
          e.failed = err.message;
          break;
        }
        await new Promise((r) => setTimeout(r, this.#exactRetryMs));
        if (this.#exact !== e) return;
      }
    }
    if (this.#exact !== e) return;
    if (e.failed) this.#emit("failed", { scope: "frame", i, reason: `lossless: ${e.failed}` });
    return this.repaint();
  }

  #askExact(i) {
    if (!this.#exactAsks.has(i)) this.#exactAsks.set(i, this.exactClient.requestFrame(i).finally(() => this.#exactAsks.delete(i)));
    return this.#exactAsks.get(i);
  }

  /** Back to the optimal-quality frame. */
  showOptimal() {
    if (!this.#exact) return;
    this.#exact = null;
    return this.repaint();
  }

  /** A frame the downloader could not deliver, withheld for the session, but a `lost` one first asked once more; index -1 is the series. */
  refused(i, reason, lost = false) {
    if (i < 0) return this.#emit("failed", { scope: "series", reason });
    if (lost && !this.#lostOnce.has(i)) {
      this.#lostOnce.add(i);
      this.#emit("failed", { scope: "frame", i, reason });
      return this.#askAgain(i);
    }
    this.store.withhold(i, reason);
    this.#emit("failed", { scope: "frame", i: i % this.#n, reason });
    if (i % this.#n === this.current) this.repaint();
  }

  /** The want sent again with `i` owed. */
  #askAgain(i) {
    this.store.lost(i);
    this.store.want(this.want(), this.decodeFirst);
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
