/** The element path's view-worker half: coded frames to fragments in a worker `MediaSource` the page's video plays. docs/design/us-element-play.md §2.2 */
import { codecString, parsePayload, sequence } from "../decode/av1-payload.js";
import { fragment, frameTicks, initSegment } from "./fmp4.js";
import { now } from "../view/clock.js";

export const headerOf = (meta) => Uint8Array.from(meta.sequenceHeader?.match(/../g) ?? [], (b) => parseInt(b, 16));

/** Why series `meta` is not a clip the element plays, or null: 8-bit 4:2:0 optimal-quality AV1 with its sequence header. */
export function unfit(meta) {
  if (meta.codec !== "av1" || !meta.lossy) return "not an optimal-quality AV1 view";
  if (!meta.sequenceHeader) return "no sequence header in the metadata";
  const s = sequence(headerOf(meta));
  if (!s || s.bits !== 8 || s.mono || s.ss[0] !== 1 || s.ss[1] !== 1) return "not 8-bit 4:2:0";
  return null;
}

const typeOf = (meta) => `video/mp4; codecs="${codecString(sequence(headerOf(meta)))}"`;

/** Why series `meta` cannot play through the element here, or null: a fit clip, MSE in a worker taking it. */
export function unplayable(meta, mse = globalThis.MediaSource) {
  const why = unfit(meta);
  if (why) return why;
  if (!mse?.canConstructInDedicatedWorker) return "no MediaSource in a worker";
  return mse.isTypeSupported(typeOf(meta)) ? null : `${typeOf(meta)} not supported`;
}

/** `?play=element-url`: why `video` cannot play series `meta`'s MP4 from its URL, or null. */
export function unplayableByUrl(meta, video) {
  return unfit(meta) ?? (video.canPlayType(typeOf(meta)) ? null : `${typeOf(meta)} not supported`);
}

/** `?play=element-url`'s source in the view worker: the video fetches the clip itself, so the downloader is asked for nothing. */
export const byUrl = { want: () => [], take() {}, refused() {} };

/** A paused video frame's luma as the painter's 8-bit grey frame: the ingest's 4:2:0 grey is full range, so Y is the sample. */
export async function lumaOf(frame) {
  const { width, height } = frame.visibleRect;
  const coded = { x: 0, y: 0, width: frame.codedWidth, height: frame.codedHeight };
  const bytes = new Uint8Array(frame.allocationSize({ rect: coded }));
  const [{ offset, stride }] = await frame.copyTo(bytes, { rect: coded });
  const rgb = { RGBA: 0, RGBX: 0, BGRA: 2, BGRX: 2 }[frame.format];
  const step = rgb === undefined ? 1 : 4;
  const at = offset + frame.visibleRect.y * stride + frame.visibleRect.x * step + (rgb ?? 0);
  const out = new Uint8Array(width * height);
  let [min, max] = [255, 0];
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const v = (out[y * width + x] = bytes[at + y * stride + x * step]);
      if (v < min) min = v;
      if (v > max) max = v;
    }
  }
  return { pixels: out.buffer, width, height, bits: 8, components: 1, signed: false, min, max, route: "element" };
}

/** Frames arrive in any order; a group is appended only whole, key frame first, each fragment placed by its own time. */
/** `?play=element`, paused: slice `i` painted by the view worker's `controller`, from `frame` (the paused video's, transferred) unless its exact frame is held. */
export async function cover(controller, { i, frame }) {
  if (frame) controller.holdView(i, await lumaOf(frame).finally(() => frame.close()));
  controller.show(i);
  await controller.repaint();
  return { held: controller.store.has(i) };
}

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
  constructor({ meta, fps, emit, post, issuedAt }) {
    this.#meta = meta;
    this.#ticks = frameTicks(fps);
    this.#emit = emit;
    this.#issuedAt = issuedAt;
    this.#media = new MediaSource();
    this.#media.addEventListener("sourceopen", () => this.#open(), { once: true });
    post(this.#media.handle);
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
