/** The view: its page half, posting intents to the view worker that holds and paints the frames. docs/client/evidence/frame-store-owner.md §3, *Built* */
import { CLOSE_DEADLINE_MS, configOf, startAndDial, watchPage } from "../transport/consumer.js";
import { now } from "./clock.js";

const SCRIPT = new URL("./view-worker.js", import.meta.url);

/** The canvas and one port to the downloader go to the view worker, events come back; `current` is the frame last asked for. */
export class View {
  current = 0;
  #n;
  #playing = false;
  #worker;
  #downloaders = [];
  #next = 0;
  #replies = new Map();
  #triggers = new AbortController();
  #emit;
  #watch;
  #started = false;
  /** Why the view worker ended: after its error or an unreadable message, nothing more is sent to it. */
  #dead = null;
  /** `?play=element`'s page half, which plays and steps the clip in place of the view worker's cine: element-page.js. */
  #element;

  /** The worker, its script loading while the page fetches what `start` needs: docs/client/evidence/frame-store-owner.md §3, *Proposed: the page dials*. */
  static boot() {
    const worker = new Worker(SCRIPT, { type: "module" });
    worker.onerror = (e) => (worker.unloaded = e.message || "its script did not load");
    return worker;
  }

  /**
   * `emit(type, event)` hears renderer, progress, shown, withheld `{i, reason}` and failed `{scope: frame | series | cache | worker, reason}`.
   * `lab`, none in the product: lab/viewer/levers.js names its fields. `booted`, from `View.boot()`.
   */
  constructor(booted, canvas, { meta, decode, keepMs, size, emit, element, lab = {} }) {
    const { watch, settle, check } = lab;
    this.#element = element;
    this.#n = meta.frameCount;
    this.#worker = booted;
    this.#worker.onerror = (e) => this.#end(this.#started ? `the view worker failed: ${e.message}` : `the view worker did not start: ${e.message || "its script did not load"}`);
    this.#worker.onmessageerror = () => this.#end("a message from the view worker could not be read");
    this.#worker.onmessage = ({ data }) => {
      this.#started = true;
      watch?.(data, "view");
      if (data.kind === "handle") return void element.attach(data.handle);
      if (data.kind === "event" && element) {
        element.heard(data);
        // Playing, the canvas is down: what the worker paints is not what the reader sees.
        if (element.playing && ["shown", "withheld", "waiting"].includes(data.type)) return;
        this.current = element.current;
        return void emit(data.type, data);
      }
      if (data.kind === "event") {
        // The cine runs on the view worker's clock, so while it plays the page's current frame is the one it painted.
        if (this.#playing && ["shown", "withheld", "waiting"].includes(data.type)) this.current = data.i;
        return void emit(data.type, data);
      }
      const r = this.#replies.get(data.id);
      this.#replies.delete(data.id);
      if (data.error) r.reject(new Error(data.error));
      else r.resolve(data.value);
    };
    const offscreen = canvas.transferControlToOffscreen();
    this.#worker.postMessage({ kind: "start", canvas: offscreen, meta, decode, keepMs, size, element: element && { fps: element.fps, byUrl: element.byUrl }, lab: { settle, check } }, [offscreen]);
    this.#emit = emit;
    element?.bind((type, event) => ((this.current = element.current), emit(type, event)), now(), {
      cover: (i, frame) => this.#call("cover", { i, frame }, frame ? [frame] : []),
      exact: () => this.#worker.postMessage({ kind: "exact" }),
    });
    this.#watch = watch;
    if (booted.unloaded) this.#end(`the view worker did not start: ${booted.unloaded}`);
  }

  /**
   * The downloader is the page's worker, started and dialled here, `firstWant` riding the start; the view worker joins it
   * at `connect`. Before the view exists, so a dialling link dials before the metadata lands: viewer/dial-link.js.
   */
  static dial(url, certHash, { worker, firstWant, ...opts }) {
    const config = configOf(opts);
    const downloader = new Worker(worker ?? new URL("../transport/downloader.js", import.meta.url), { type: "module" });
    const unstarted = Promise.withResolvers();
    downloader.onerror = (e) => unstarted.reject(new Error(`the downloader did not start: ${e.message || "its script did not load"}`));
    unstarted.promise.catch(() => {});
    const { port1, port2 } = new MessageChannel();
    downloader.postMessage({ kind: "link", port: port1 }, [port1]);
    startAndDial(downloader, url, certHash, { ...config, want: firstWant });
    return { downloader, port: port2, url, certHash, config, sent: firstWant ?? [], unstarted: unstarted.promise };
  }

  /** The view worker joins a downloader `View.dial` started, dialling here unless given one; after this the page never talks to it. */
  connect(url, certHash, opts, issuedAt, dialled = View.dial(url, certHash, opts)) {
    watchPage(() => this.#worker.postMessage({ kind: "trigger" }), this.#triggers.signal);
    return this.#join("connect", dialled, issuedAt);
  }

  /** An optimal-quality series' exact series, on a second downloader linked the same way, which the view worker dials. */
  connectExact(url, certHash, { worker, ...config }) {
    const downloader = new Worker(worker ?? new URL("../transport/downloader.js", import.meta.url), { type: "module" });
    const unstarted = Promise.withResolvers();
    downloader.onerror = (e) => unstarted.reject(new Error(`the downloader did not start: ${e.message || "its script did not load"}`));
    const { port1, port2 } = new MessageChannel();
    downloader.postMessage({ kind: "link", port: port1 }, [port1]);
    return this.#join("connectExact", { downloader, port: port2, url, certHash, config, sent: [], unstarted: unstarted.promise });
  }

  #join(kind, { downloader, port, url, certHash, config, sent, unstarted }, issuedAt) {
    this.#downloaders.push(downloader);
    unstarted.catch((e) => this.#emit("failed", { scope: "series", reason: e.message }));
    if (this.#watch) downloader.onmessage = ({ data }) => this.#watch(data, "downloader");
    // The view worker's consumer hears nothing from a downloader that never ran, so the page ends the wait.
    return Promise.race([this.#call(kind, { port, url, certHash, opts: config, issuedAt, sent }, [port]), unstarted]);
  }

  /** Fatal: the view is gone, said once, and every call still waiting fails with it. */
  #end(reason) {
    if (this.#dead) return;
    this.#dead = reason;
    this.#worker.terminate();
    for (const d of this.#downloaders) d.terminate();
    this.#emit("failed", { scope: "worker", reason });
    for (const r of this.#replies.values()) r.reject(new Error(reason));
    this.#replies.clear();
  }

  #call(kind, args = {}, transfer = []) {
    if (this.#dead) return Promise.reject(new Error(this.#dead));
    const id = this.#next++;
    return new Promise((resolve, reject) => {
      this.#replies.set(id, { resolve, reject });
      this.#worker.postMessage({ kind, id, ...args }, transfer);
    });
  }

  show(i) {
    this.current = (i + this.#n) % this.#n;
    if (this.#element) return void this.#element.show(this.current);
    this.#worker.postMessage({ kind: "show", i: this.current });
  }

  /** The current slice from the optimal-quality series' exact series, from now on. */
  exact() {
    if (this.#element) return void this.#element.press();
    this.#worker.postMessage({ kind: "exact" });
  }

  setDisplay(display) {
    this.#worker.postMessage({ kind: "display", display });
  }

  resize(size) {
    this.#worker.postMessage({ kind: "size", size });
  }

  repaint() {
    return this.#call("repaint");
  }

  valueAt(x, y) {
    return this.#call("valueAt", { x, y });
  }

  ledger(lab) {
    return this.#call("ledger", lab);
  }

  telemetry() {
    return this.#call("telemetry");
  }

  strip() {
    return this.#call("strip");
  }

  /**
   * Cine on the view worker's own timer, the next frame due one period from now; a lab names its frame 0's time `t0`
   * and another tick `source`, or `posted` for the page's `tick`s: client/view/clock.js.
   */
  play(fps, t0 = now() - this.current * (1000 / fps), source = "timeout") {
    if (this.#element) return void this.#element.play();
    this.#playing = true;
    this.#worker.postMessage({ kind: "play", fps, t0, source });
  }

  tick(t, vsync) {
    this.#worker.postMessage({ kind: "tick", t, vsync });
  }

  pause() {
    if (this.#element) return void (this.#element.pause(), (this.current = this.#element.current));
    this.#playing = false;
    this.#worker.postMessage({ kind: "pause" });
  }

  get playing() {
    return this.#element?.playing ?? this.#playing;
  }

  /** Each paint of the cine since `play`: client/view/clock.js; under the element, each of the video's frame callbacks. */
  cine() {
    return this.#element ? Promise.resolve(this.#element.log) : this.#call("cine");
  }

  /** The viewer check's in-worker half, phase by phase, from the module `lab.check` named. */
  check(phase, args) {
    return this.#call("check", { phase, args });
  }

  close() {
    this.#triggers.abort();
    // Past the consumer's own close deadline, the page ends the downloaders it started.
    this.#call("close").finally(() => setTimeout(() => this.#downloaders.forEach((d) => d.terminate()), CLOSE_DEADLINE_MS));
  }
}
