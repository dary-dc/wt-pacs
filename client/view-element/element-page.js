/**
 * The element path's page half: the video under the canvas, on the clip's own clock. Playing, the canvas is down and the label
 * claims nothing; paused, the canvas is up, holding the slice under the hand as the paused video's own picture or as its exact
 * frame, so every exact claim is the view worker's, as on our path. With `seeks`, the video never plays: our clock seeks it
 * frame by frame, the canvas down but on a slice shown exact (us-element-exact.md §4, D). docs/design/us-element-play.md §2.3
 */
import { TIMESCALE, frameTicks } from "./fmp4.js";
import { unplayable, unplayableByUrl } from "./element.js";
import { now } from "../view/clock.js";

/** The frame whose interval holds media time `t` (s, read to 0.1 ms: engines round it), a time past the last naming the last: us-element-exact.md E3. */
export const frameAt = (t, n, fps) => Math.min(n - 1, Math.max(0, Math.floor((t + 1e-4) * fps)));

/** Each video frame callback's fields, kept for the lab's reading: protocol C, us-element.md §7.4. */
const LOG_CAP = 20000;
const nextFrame = () => new Promise((r) => requestAnimationFrame(r));

/**
 * The page half under `canvas` for series `meta`, or only a `note` saying why not: the series' form, then the engine's MSE in a
 * worker, or with `url` its MP4 played from that URL.
 */
export function elementOf(meta, canvas, { fps, seeks, url }) {
  const video = document.createElement("video");
  const why = url ? unplayableByUrl(meta, video) : unplayable(meta);
  if (why) return { note: `element not used: ${why}` };
  video.id = "element";
  canvas.before(video);
  document.body.classList.add("element");
  const note = url ? "play element from its MP4" : seeks ? "play element by seeks" : "play element";
  return { player: new ElementPlayer(video, { n: meta.frameCount, fps, seeks, url }), note };
}

export class ElementPlayer {
  current = 0;
  log = [];
  #video;
  #n;
  #fps;
  #emit = () => {};
  #issuedAt = 0;
  /** The view worker's `cover(i, frame)` and `exact()`. */
  #worker = null;
  /** Slices shown exact: the video is never seeked to one (E1). */
  #exact = new Set();
  /** The page's own seek in flight, `{ i, presented, press }`: only its callback settles it; null takes the next paused callback (E6). */
  #seek = null;
  #mine = false;
  #presented = 0;
  #lastShown = -1;
  #covered = true;
  #press = false;
  /** A step asked while playing: taken once the pause has settled the frame it stopped on. */
  #then = null;
  #seeks;
  /** With `seeks`, while playing: the clock's loop, which stops when this is no longer it. */
  #clock = null;

  constructor(video, { n, fps, seeks = false, url = null }) {
    this.#video = video;
    this.byUrl = Boolean(url);
    this.#n = n;
    this.#seeks = seeks;
    // The rate the fragments are timed at, in whole ticks: mapped at the clip's own rate, a frame can name its predecessor.
    this.#fps = TIMESCALE / frameTicks(fps);
    Object.assign(video, { muted: true, loop: true, playsInline: true, disablePictureInPicture: true, controls: false });
    document.body.classList.add("covered");
    video.addEventListener("enterpictureinpicture", () => video.pause());
    document.addEventListener("fullscreenchange", () => document.fullscreenElement === video && (video.pause(), document.exitFullscreen()));
    video.addEventListener("pause", () => this.#paused());
    // Any play, a media key's too: the canvas leaves with the label, unawaited (us-element-play.md §6).
    video.addEventListener("play", () => (this.#cover(false), this.#playing(this.current)));
    video.addEventListener("seeking", () => (this.#mine ? (this.#mine = false) : video.paused && (this.#seek = null)));
    video.addEventListener("seeked", () => this.#seeked());
    video.requestVideoFrameCallback((t, m) => this.#presentedAt(t, m));
    if (url) {
      for (const ev of ["progress", "canplaythrough", "suspend"]) video.addEventListener(ev, () => this.#loaded());
      Object.assign(video, { preload: "auto", src: url });
    }
  }

  /** `?play=element-url`: the frames the video holds from the start, as the view worker's progress says it. */
  #loaded() {
    const b = this.#video.buffered;
    const have = b.length && b.start(0) === 0 ? Math.min(this.#n, Math.round(b.end(0) * this.#fps)) : 0;
    const fillMs = have === this.#n ? now() - this.#issuedAt : null;
    const seen = { exact: 0, inexact: 0, unchecked: have, routes: { element: have } };
    this.#emit("progress", { have, total: this.#n, seen, fillMs, at: now() });
  }

  bind(emit, issuedAt, worker) {
    this.#emit = emit;
    this.#issuedAt = issuedAt;
    this.#worker = worker;
    if (this.byUrl) this.#loaded();
  }

  /** E7: a load presents frame 0 while paused; the canvas is up from the start and drawn at frame 0's callback. */
  attach(handle) {
    this.#video.srcObject = handle;
  }

  /** What the view worker said: a slice it painted exact is never seeked to again. */
  heard({ type, i, quality }) {
    if (type === "shown" && quality === "lossless") this.#exact.add(i);
  }

  #presentedAt(t, m) {
    this.#video.requestVideoFrameCallback((t2, m2) => this.#presentedAt(t2, m2));
    const i = frameAt(m.mediaTime, this.#n, this.#fps);
    const paused = this.#video.paused;
    if (this.log.length < LOG_CAP) this.log.push({ at: now(), t, i, mediaTime: m.mediaTime, expected: m.expectedDisplayTime, presented: m.presentedFrames, paused });
    this.#presented = m.presentedFrames;
    this.#lastShown = i;
    if (!paused) return this.#playing(i);
    const s = this.#seek;
    if (s && (m.presentedFrames <= s.presented || i !== s.i)) return;
    this.#seek = null;
    this.current = i;
    this.#landed(i, s?.press);
  }

  /** The video on slice `i`: playing by seeks, the canvas leaves and the label claims nothing; paused, the slice is settled. */
  #landed(i, press) {
    if (!this.#clock) return this.#settle(i, press);
    this.#cover(false);
    this.#playing(i);
  }

  #playing(i) {
    this.current = i;
    this.#emit("shown", { i, quality: "element", drawnMs: now() - this.#issuedAt, firstShownMs: null, about: { route: "element" } });
  }

  /** Slice `i` on the canvas, drawn before it is shown (E2), from the paused video unless shown exact; then, for a press, asked exact. */
  async #settle(i, press = false) {
    const frame = this.#exact.has(i) ? null : new VideoFrame(this.#video);
    const { held } = await this.#worker.cover(i, frame);
    if (!this.#video.paused || (this.#clock && i !== this.current)) return;
    // The canvas shows what the worker last painted and labelled, whichever slice; its reply may come before that picture
    // reaches the page (design review D1), so it rises a rendering step later.
    if (!this.#covered && held) await nextFrame();
    if (this.#video.paused) this.#cover(true);
    if (press && i === this.current) this.#worker.exact();
  }

  #cover(up) {
    this.#covered = up;
    document.body.classList.toggle("covered", up);
  }

  /** E4 and E6: every pause, the page's or not, names the frame of `currentTime` and settles it; a slice not exact is then sought to its middle. */
  #paused() {
    const i = frameAt(this.#video.currentTime, this.#n, this.#fps);
    const press = this.#press;
    this.#press = false;
    this.current = i;
    if (this.#exact.has(i)) this.#settle(i, press);
    else {
      this.#settle(i);
      this.#seekTo(i, press);
    }
    if (this.#then !== null) this.show(this.#then);
  }

  /** E6: a seek onto the frame already presented may bring no callback, so it is settled at `seeked`. */
  #seeked() {
    const s = this.#seek;
    if (!s || !this.#video.paused || this.#presented !== s.presented || this.#lastShown !== s.i) return;
    if (frameAt(this.#video.currentTime, this.#n, this.#fps) !== s.i) return;
    this.#seek = null;
    this.#landed(s.i, s.press);
  }

  #seekTo(i, press = false) {
    this.#seek = { i, presented: this.#presented, press };
    this.#mine = true;
    this.#video.currentTime = (i + 0.5) / this.#fps;
  }

  /** A paused step: a slice shown exact is drawn with no seek (E1); any other is sought, its last picture up until its callback. */
  show(i) {
    this.#run(null);
    this.#then = this.#video.paused ? null : i;
    if (this.#then !== null) return void this.#video.pause();
    this.current = i;
    if (this.#exact.has(i)) return void ((this.#seek = null), this.#settle(i));
    this.#worker.cover(i, null);
    this.#seekTo(i);
  }

  /** The lossless press: while playing, the pause names the frame and its callback asks it (E4); paused, the slice under the hand. */
  press() {
    if (this.#clock) return this.#stop(true);
    if (this.#video.paused) return this.#worker.exact();
    this.#press = true;
    this.#video.pause();
  }

  play() {
    if (!this.#seeks) return this.#video.play();
    if (this.#clock) return;
    const period = 1000 / this.#fps;
    const t0 = now() - (this.current + 1) * period;
    const tick = () => {
      if (this.#clock !== tick) return;
      requestAnimationFrame(tick);
      const i = Math.floor((now() - t0) / period) % this.#n;
      // A seek still in flight: the frames due meanwhile are not shown, and the clock does not wait for it.
      if (this.#seek || i === this.current) return;
      this.current = i;
      if (this.#exact.has(i)) return void this.#settle(i);
      this.#seekTo(i);
    };
    this.#run(tick);
    this.#playing(this.current);
    tick();
  }

  /** The clock started or stopped, told on the video as `clock` for the page's play button. */
  #run(tick) {
    if (this.#clock === tick) return;
    this.#clock = tick;
    this.#video.dispatchEvent(new Event("clock"));
  }

  pause() {
    if (this.#clock) return this.#stop();
    this.#video.pause();
  }

  /** The clock stops on the slice the video holds, settled as a pause (E4); a seek in flight is settled at its callback. */
  #stop(press = false) {
    this.#run(null);
    if (this.#seek) this.#seek.press ||= press;
    else this.#settle(this.current, press);
  }

  get fps() {
    return this.#fps;
  }

  get playing() {
    return this.#clock !== null || !this.#video.paused;
  }
}
