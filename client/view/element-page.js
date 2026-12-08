/**
 * The element path's page half: the video under the canvas, on the clip's own clock. No exact claim is made on it: the
 * lossless button stays hidden while the element plays a series. docs/design/us-element-play.md §2.3
 */
import { now } from "./clock.js";

/** The frame whose interval holds media time `t`, a time at or past the last interval naming the last frame: us-element-exact.md E3. */
export const frameAt = (t, n, fps) => Math.min(n - 1, Math.max(0, Math.floor(t * fps + 1e-6)));

/** Each video frame callback's fields, kept for the lab's reading: protocol C, us-element.md §7.4. */
const LOG_CAP = 20000;

export class ElementPlayer {
  current = 0;
  log = [];
  #video;
  #n;
  #fps;
  #emit = () => {};
  #issuedAt = 0;
  #firstShownMs = null;

  constructor(video, { n, fps }) {
    this.#video = video;
    this.#n = n;
    this.#fps = fps;
    Object.assign(video, { muted: true, loop: true, playsInline: true, disablePictureInPicture: true, controls: false });
    video.addEventListener("enterpictureinpicture", () => video.pause());
    document.addEventListener("fullscreenchange", () => document.fullscreenElement === video && (video.pause(), document.exitFullscreen()));
    video.requestVideoFrameCallback((t, m) => this.#presented(t, m));
  }

  /** `emit(type, event)` as the view's; `issuedAt` the page's start, for the first picture's time. */
  bind(emit, issuedAt) {
    this.#emit = emit;
    this.#issuedAt = issuedAt;
  }

  attach(handle) {
    this.#video.srcObject = handle;
  }

  #presented(t, m) {
    this.#video.requestVideoFrameCallback((t2, m2) => this.#presented(t2, m2));
    const i = frameAt(m.mediaTime, this.#n, this.#fps);
    if (this.log.length < LOG_CAP) this.log.push({ at: now(), t, i, mediaTime: m.mediaTime, expected: m.expectedDisplayTime, presented: m.presentedFrames, paused: this.#video.paused });
    if (!this.#video.paused) this.current = i;
    const drawnMs = now() - this.#issuedAt;
    this.#firstShownMs ??= drawnMs;
    this.#emit("shown", { i, quality: "element", drawnMs, firstShownMs: this.#firstShownMs, about: { route: "element" } });
  }

  /** A paused step: the frame's middle, so a rounding of the media time cannot land on its neighbour. */
  show(i) {
    this.current = i;
    if (!this.#video.paused) this.#video.pause();
    this.#video.currentTime = (i + 0.5) / this.#fps;
  }

  play() {
    return this.#video.play();
  }

  pause() {
    this.#video.pause();
    this.current = frameAt(this.#video.currentTime, this.#n, this.#fps);
  }

  get fps() {
    return this.#fps;
  }

  get playing() {
    return !this.#video.paused;
  }

  /** The video's own counts: frames decoded and dropped since the load. */
  quality() {
    const q = this.#video.getVideoPlaybackQuality();
    return { total: q.totalVideoFrames, dropped: q.droppedVideoFrames };
  }
}
