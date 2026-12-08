/** The element path's view-worker half: coded frames to fragments in a worker `MediaSource` the page's video plays. docs/design/us-element-play.md §2.2 */
import { codecString, parsePayload, sequence } from "../decode/av1-payload.js";
import { fragment, frameTicks, initSegment } from "../decode/fmp4.js";
import { now } from "./clock.js";

export const headerOf = (meta) => Uint8Array.from(meta.sequenceHeader?.match(/../g) ?? [], (b) => parseInt(b, 16));

/** Why series `meta` cannot play through the element here, or null: 8-bit 4:2:0 optimal-quality AV1 with its sequence header, MSE in a worker taking it. */
export function unplayable(meta, mse = globalThis.MediaSource) {
  if (meta.codec !== "av1" || !meta.lossy) return "not an optimal-quality AV1 view";
  if (!meta.sequenceHeader) return "no sequence header in the metadata";
  const s = sequence(headerOf(meta));
  if (!s || s.bits !== 8 || s.mono || s.ss[0] !== 1 || s.ss[1] !== 1) return "not 8-bit 4:2:0";
  if (!mse?.canConstructInDedicatedWorker) return "no MediaSource in a worker";
  const type = `video/mp4; codecs="${codecString(s)}"`;
  return mse.isTypeSupported(type) ? null : `${type} not supported`;
}

/** Frames arrive in any order; a group is appended only whole, key frame first, each fragment placed by its own time. */
export class ElementSource {
  have = 0;
  fillMs = null;
  #meta;
  #ticks;
  #emit;
  #issuedAt;
  #groups = new Map();
  #queue = [];
  #buffer = null;
  #media;

  /** `post(handle)` hands the page the handle to attach; `emit` as the controller's. */
  constructor({ meta, fps, emit, post, issuedAt = now() }) {
    this.#meta = meta;
    this.#ticks = frameTicks(fps);
    this.#emit = emit;
    this.#issuedAt = issuedAt;
    this.#media = new MediaSource();
    this.#media.addEventListener("sourceopen", () => this.#open(), { once: true });
    post(this.#media.handle);
  }

  set issuedAt(t) {
    this.#issuedAt = t;
  }

  want() {
    return [...Array(this.#meta.frameCount).keys()];
  }

  #open() {
    const header = headerOf(this.#meta);
    this.#buffer = this.#media.addSourceBuffer(`video/mp4; codecs="${codecString(sequence(header))}"`);
    this.#buffer.addEventListener("updateend", () => this.#pump());
    this.#buffer.addEventListener("error", () => this.#emit("failed", { scope: "series", reason: "element: an append was refused" }));
    this.#queue.unshift(initSegment(header, this.#meta.width, this.#meta.height));
    this.#pump();
  }

  take({ frameIndex: i, bytes, ack }) {
    ack?.();
    const { g } = this.#meta.lossy;
    const n = this.#meta.frameCount;
    const j = Math.floor(i / g);
    const group = this.#groups.get(j) ?? new Map();
    this.#groups.set(j, group.set(i, parsePayload(bytes).frames[0]));
    this.have += 1;
    if (group.size === Math.min(g, n - j * g)) {
      this.#groups.delete(j);
      for (let k = j * g; k < j * g + group.size; k++) this.#queue.push(fragment(group.get(k), k, k === j * g, this.#ticks));
      this.#pump();
    }
    if (this.have === n) this.fillMs = now() - this.#issuedAt;
    const seen = { exact: 0, inexact: 0, unchecked: this.have, routes: { element: this.have } };
    this.#emit("progress", { have: this.have, total: n, seen, fillMs: this.fillMs, at: now() });
  }

  refused(i, reason) {
    this.#emit("failed", { scope: "frame", i, reason });
  }

  #pump() {
    if (!this.#buffer || this.#buffer.updating || this.#media.readyState !== "open") return;
    const next = this.#queue.shift();
    if (next) return void this.#buffer.appendBuffer(next);
    // Every fragment in: the clip's duration is what is buffered, so it ends and loops there.
    if (this.have === this.#meta.frameCount && !this.#groups.size) this.#media.endOfStream();
  }
}
