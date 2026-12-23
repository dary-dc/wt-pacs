/**
 * The page side of the downloader. Holds one waiter per asked frame, so `stats` is answerable
 * without a round trip, and takes asked frames at once and fill frames at background priority.
 * docs/ARCHITECTURE.md §The consumer
 */
import { now } from "../view/clock.js";

/** How long a closed client waits for the downloader's answer before ending it anyway. */
export const CLOSE_DEADLINE_MS = 1_000;
/** What `opts.decoder.codec` may name; absent is HTJ2K. docs/av1/adr-unit.md §1 */
const CODECS = ["htj2k", "av1"];

/** Every key the downloader's start reads, with its unit; `configOf` refuses any other by name. docs/design/api-v0.md §5 */
export const PRODUCT_KEYS = {
  transport: "URL of the TransportSession module",
  transportFile: "absolute URL of the series' transport file, re-read before a re-dial",
  wsUrl: "URL of the WebSocket fallback",
  decoder: "the decoder's own options, handed to each decoder whole",
  decoders: "decoder workers",
  perDecoder: "frames outstanding on one decoder",
  askDepth: "frames of a want asked at once",
  digests: "xxh3-64 hex per frame index, null where a frame has none",
  groupLength: "frames per coded group",
  frameCount: "frames in the series",
  levels: "a level series' layout, `frames` its level pictures",
  cache: "the series' cache key and identity, or false",
  keepMs: "ms of the link's goodput kept coded past the decoded frames; Infinity to the series' end",
  want: "frame indices, the first want",
  decodeFirst: "frames of `want` decoded, the rest kept coded",
};
/** The lab's, from its pages and the viewer's `?opts` (lab/viewer/levers.js), which the deployed host refuses. */
export const LAB_KEYS = {
  decode: "false: frames delivered coded",
  survival: "false, or deadlines in ms and a re-dial count",
  readMin: "bytes",
  startOnNeed: "boolean",
  recycleAtBytes: "bytes",
  networkChange: '"redial" or "recycle": a session dialled at a network change',
  transportFileOnFailure: "boolean: the transport file read after a failed dial, not before each re-dial",
  decoderWorker: "URL of a worker in place of decode/decoder.js",
  oneDownloader: "true: the view's exact frames asked on this downloader as entries frameCount.. of its series",
  pixels: '"shared"',
  pause: '"fill", "keep" or "stop": the fill, the keep part only, or the fill and its streams, paused while an exact frame is owed',
  stopOnLeave: "true: an exact frame's ask cancelled and its stream stopped once the reader leaves its slice",
};

export class DownloaderClient {
  #worker;
  #waiters = new Map();
  #closedReason = null;
  #onFrame;
  #onError;
  #ready;
  #resolveReady;
  #rejectReady;
  #started = false;
  #telemetry = [];
  #resumedAt = [];
  /** Frames the downloader's cache took, kept ahead or after their decode, and the most bytes that waited for a write. */
  #cached = { ahead: 0, decoded: 0, waitingPeak: 0 };
  #recycledAt = [];
  /** The frames the downloader's cache holds, by index, as it tells them: those an earlier visit left, then each kept or dropped. */
  kept = new Set();
  #ending = null;
  /** Per route, frames delivered `exact` true, false and unchecked. docs/adr/exactness-in-production.md */
  #exact = {};
  /** Frames delivered since last filled: a failure of one is a decoder lost before the ack, dropped. docs/ARCHITECTURE.md §The downloader */
  #delivered = new Set();
  /** Set under the view worker: a fill frame is acked by its receiver, through `frame.ack`. docs/client/evidence/frame-store-owner.md §3, *Built* */
  #heldAcks;

  constructor(opts) {
    this.#onFrame = opts.onFrame ?? (() => {});
    this.#onError = opts.onError ?? (() => {});
    this.#heldAcks = Boolean(opts.heldAcks);
    // The downloader is the page's, linked here by a port; the page sees its script fail. docs/client/evidence/frame-store-owner.md §3, *Built*
    this.#worker = opts.port;
    this.#worker.onmessage = (e) => this.#fromDownloader(e.data);
    this.#ready = new Promise((resolve, reject) => {
      this.#resolveReady = resolve;
      this.#rejectReady = reject;
    });
  }

  /** Every option but the page's own goes to the downloader, so must survive structured clone; `dialled`: the page started it (docs/client/evidence/frame-store-owner.md §3). */
  static async connect(url, certHash, opts) {
    const { onFrame, onError, port, heldAcks, dialled, ...rest } = opts;
    const config = configOf(rest);
    const c = new DownloaderClient({ onFrame, onError, port, heldAcks });
    try {
      if (!dialled) await startAndDial(c.#worker, url, certHash, config);
      await c.#ready;
    } catch (e) {
      // No client comes back to close, so what it started ends here.
      c.#end(String(e?.message ?? e));
      throw e;
    }
    return c;
  }

  #fromDownloader(m) {
    if (m.kind === "started") {
      this.#started = true;
      return void this.#resolveReady();
    }
    if (m.kind === "pixel-port") {
      // `onmessage`, not `addEventListener`: only it starts the port and releases the frames queued on it.
      m.port.onmessage = ({ data }) => this.#deliver(data);
      // The event names no frame: the downloader asks again whatever that decoder holds unacknowledged.
      m.port.onmessageerror = () => this.#worker.postMessage({ kind: "undelivered", decoder: m.decoder });
      return;
    }
    if (m.kind === "frame") return void this.#deliver(m);
    if (m.kind === "cached") return void this.#cache(m);
    if (m.kind === "kept") return void m.indices.forEach((i) => this.kept.add(i));
    if (m.kind === "uncached") return void this.kept.delete(m.index);
    if (m.kind === "telemetry") return void this.#telemetry.shift()?.({ ...m, cached: { ...this.#cached } });
    if (m.kind === "resumed") return void this.#resumedAt.push(now());
    if (m.kind === "recycled") return void this.#recycledAt.push(now());
    if (m.kind === "failed") {
      // A failure before `started` is the start itself failing: connect must reject, not hang.
      if (!this.#started) return void this.#rejectReady(new Error(`the downloader failed to start: ${m.reason}`));
      // Index -1 after the start is the last decoder lost: each frame it strands is failed by name.
      if (m.index < 0) return;
      return void this.#failOne(m.index, m.reason, m.lost === true);
    }
    if (m.kind === "closed") return void this.#end(m.reason);
  }

  #cache({ index, ahead, kept, waitingPeak }) {
    if (kept) this.kept.add(index);
    this.#cached[ahead ? "ahead" : "decoded"] += 1;
    this.#cached.waitingPeak = waitingPeak;
  }

  #deliver(m) {
    const w = this.#waiters.get(m.index);
    const bytes = ArrayBuffer.isView(m.pixels) ? m.pixels : new Uint8Array(m.pixels);
    const frame = {
      frameIndex: m.index,
      bytes,
      timing: { askMs: m.stamps?.ask ?? 0, lastChunkMs: m.stamps?.lastByte ?? 0 },
      info: m,
    };
    const ack = () => this.#worker.postMessage({ kind: "ack", index: m.index });
    if (w || !this.#heldAcks) ack();
    else frame.ack = ack;
    this.#delivered.add(m.index);
    if (m.route) {
      const n = (this.#exact[m.route] ??= { true: 0, false: 0, unchecked: 0 });
      n[m.exact] += 1;
    }
    if (w) {
      this.#waiters.delete(m.index);
      w.resolve(frame);
      return;
    }
    // A fill frame nobody is waiting on: background priority, so a paint never waits behind it.
    this.#onFrame(frame);
  }

  #failOne(index, reason, lost) {
    const w = this.#waiters.get(index);
    // Nobody is waiting on it, so it is a fill frame: the refusal reaches the consumer here or nowhere.
    if (!w) return void (this.#delivered.has(index) || this.#onError({ frameIndex: index, reason, lost }));
    this.#waiters.delete(index);
    w.reject(Object.assign(new Error(`frame ${index} unavailable: ${reason}`), { lost }));
  }

  #failAll(reason) {
    this.#closedReason ??= reason;
    this.#rejectAll(this.#closedReason);
  }

  #rejectAll(reason) {
    for (const [index, w] of this.#waiters) w.reject(new Error(`frame ${index} unavailable: ${reason}`));
    this.#waiters.clear();
  }

  #waitFor(index) {
    if (this.#closedReason) {
      return Promise.reject(new Error(`frame ${index} unavailable: ${this.#closedReason}`));
    }
    if (this.#waiters.has(index)) return Promise.reject(new Error(`frame ${index} already requested`));
    // No timer here: the downloader settles every ask, and only it can see the bytes a deadline needs.
    return new Promise((resolve, reject) => this.#waiters.set(index, { resolve, reject }));
  }

  requestFrame(index) {
    const p = this.#waitFor(index);
    this.#worker.postMessage({ kind: "ask", index });
    return p;
  }

  /** Lab key `stopOnLeave`: the ask rejected at once as `cancelled`, and its stream stopped. */
  cancel(index) {
    const w = this.#waiters.get(index);
    if (!w) return;
    this.#waiters.delete(index);
    w.reject(Object.assign(new Error(`frame ${index} cancelled`), { cancelled: true }));
    this.#worker.postMessage({ kind: "cancel", index });
  }

  /** The frames wanted, in order, replacing the last want, the first `decodeFirst` decoded; what is owed stays owed. docs/client/evidence/frame-store-owner.md §3, *Built* */
  want(indices, decodeFirst = indices.length) {
    for (const i of indices) this.#delivered.delete(i);
    this.#worker.postMessage({ kind: "want", indices, decodeFirst });
  }

  stats() {
    return { closed: this.#closedReason, inFlight: this.#waiters.size, resumedAt: [...this.#resumedAt], recycledAt: [...this.#recycledAt], exact: structuredClone(this.#exact), cached: { ...this.#cached } };
  }

  /** For the telemetry: the session's own counters (null where the browser keeps none), `arrivals`, and `cached`. */
  telemetry() {
    if (this.#closedReason) return Promise.resolve(this.#ended());
    const answer = new Promise((r) => this.#telemetry.push(r));
    this.#worker.postMessage({ kind: "telemetry" });
    return answer;
  }

  #ended() {
    return { link: null, arrivals: null, cached: { ...this.#cached } };
  }

  close() {
    this.#closedReason ??= "closed by the consumer";
    this.#worker.postMessage({ kind: "close" });
    this.#ending ??= setTimeout(() => this.#end("closed by the consumer"), CLOSE_DEADLINE_MS);
  }

  /** Nested workers end with the worker that started them, so this ends the decoders too; a port's worker is the page's to end. */
  #end(reason) {
    clearTimeout(this.#ending);
    (this.#worker.terminate ?? this.#worker.close).call(this.#worker);
    this.#failAll(reason);
    for (const answer of this.#telemetry.splice(0)) answer(this.#ended());
  }

  check() {
    this.#worker.postMessage({ kind: "check" });
  }

  pause(on) {
    this.#worker.postMessage({ kind: "pause", on });
  }
}

/** `opts` as the downloader's configuration; throws what no downloader can start with, before anything starts. */
export function configOf(opts) {
  const unknown = Object.keys(opts).find((k) => !(k in PRODUCT_KEYS) && !(k in LAB_KEYS));
  if (unknown !== undefined) throw new Error(`unknown option "${unknown}"`);
  // A frame handed to the wrong decoder can decode to something.
  const codec = opts.decoder?.codec ?? "htj2k";
  if (!CODECS.includes(codec)) throw new Error(`unknown codec "${codec}"`);
  // A group is asked whole, so its last frame has to be known. docs/av1/adr-unit.md §3
  const g = opts.groupLength ?? 1;
  if (!Number.isInteger(g) || g < 1 || (g > 1 && !Number.isInteger(opts.frameCount))) {
    throw new Error(`groupLength ${g} needs a whole number ≥ 1, and above 1 the series' frameCount`);
  }
  if (!globalThis.crossOriginIsolated && opts.decode !== false) {
    throw new Error("the cine's clock waits on a SharedArrayBuffer: serve the page cross-origin isolated");
  }
  return opts;
}

/** Only the dial needs the URL, so the worker graph boots before it: `url` and `certHash` may be promises. docs/ARCHITECTURE.md */
export async function startAndDial(downloader, url, certHash, config) {
  downloader.postMessage({ kind: "start", config });
  downloader.postMessage({ kind: "dial", url: await url, certHash: await certHash });
}

/** The triggers a worker cannot see; the downloader decides whether any of them means anything. */
export function watchPage(check, signal) {
  if (typeof document === "undefined") return;
  addEventListener("pageshow", check, { signal });
  for (const ev of ["freeze", "resume"]) document.addEventListener(ev, check, { signal });
  document.addEventListener(
    "visibilitychange",
    () => document.visibilityState === "visible" && check(),
    { signal },
  );
}
