/** The view: its page half, posting intents to the view worker that holds and paints the frames. docs/adr/frame-path.md §3, *Built* */
import { CLOSE_DEADLINE_MS, refuseUnstartable, startAndDial, watchPage } from "../transport/consumer.js";
import { now } from "./clock.js";
import { slotsFor } from "./controller.js";

const SCRIPT = new URL("./view-worker.js", import.meta.url);

/** The canvas and one port to the downloader go to the view worker, events come back; `current` is the frame last asked for. */
export class View {
  current = 0;
  #n;
  #meta;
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

  /** The worker, its script loading while the page fetches what `start` needs: docs/adr/frame-path.md §3, *Proposed: the page dials*. */
  static boot() {
    const worker = new Worker(SCRIPT, { type: "module" });
    worker.onerror = (e) => (worker.unloaded = e.message || "its script did not load");
    return worker;
  }

  /**
   * `emit(type, event)` hears renderer, progress, shown, withheld `{i, reason}` and failed `{scope: frame | series | cache | worker, reason}`.
   * `lab`, none in the product: lab/viewer/levers.js names its fields.
   */
  /** `booted`, from `View.boot()`; `paintAfterPair`: nothing is painted until `paired()`. */
  constructor(booted, canvas, { meta, fillMode, keepAhead = false, size, emit, paintAfterPair = false, lab = {} }) {
    const { watch, settle, check } = lab;
    this.#n = meta.frameCount;
    this.#meta = meta;
    this.#worker = booted;
    this.#worker.onerror = (e) => this.#end(this.#started ? `the view worker failed: ${e.message}` : `the view worker did not start: ${e.message || "its script did not load"}`);
    this.#worker.onmessageerror = () => this.#end("a message from the view worker could not be read");
    this.#worker.onmessage = ({ data }) => {
      this.#started = true;
      watch?.(data, "view");
      if (data.kind === "event") {
        // The cine runs on the view worker's clock, so while it plays the page's current frame is the one it painted.
        if (this.#playing && (data.type === "shown" || data.type === "withheld")) this.current = data.i;
        return void emit(data.type, data);
      }
      const r = this.#replies.get(data.id);
      this.#replies.delete(data.id);
      if (data.error) r.reject(new Error(data.error));
      else r.resolve(data.value);
    };
    const offscreen = canvas.transferControlToOffscreen();
    this.#worker.postMessage({ kind: "start", canvas: offscreen, meta, fillMode, keepAhead, size, paintAfterPair, lab: { settle, check } }, [offscreen]);
    this.#emit = emit;
    this.#watch = watch;
    if (booted.unloaded) this.#end(`the view worker did not start: ${booted.unloaded}`);
  }

  /**
   * The downloader is the page's worker, linked to the view worker by one channel. The page starts it and dials,
   * `firstWant` riding the start, and the view worker joins it; after this the page never talks to it.
   */
  connect(url, certHash, opts, issuedAt) {
    watchPage(() => this.#worker.postMessage({ kind: "trigger" }), this.#triggers.signal);
    return this.#link("connect", url, certHash, opts, issuedAt);
  }

  /** An optimal-quality series' exact series, on a second downloader linked the same way, which the view worker dials. */
  connectExact(url, certHash, opts) {
    return this.#link("connectExact", url, certHash, opts);
  }

  #link(kind, url, certHash, { worker, firstWant, ...config }, issuedAt) {
    const downloader = new Worker(worker ?? new URL("../transport/downloader.js", import.meta.url), { type: "module" });
    this.#downloaders.push(downloader);
    const unstarted = Promise.withResolvers();
    downloader.onerror = (e) => {
      const reason = `the downloader did not start: ${e.message || "its script did not load"}`;
      this.#emit("failed", { scope: "series", reason });
      unstarted.reject(new Error(reason));
    };
    if (this.#watch) downloader.onmessage = ({ data }) => this.#watch(data, "downloader");
    const { port1, port2 } = new MessageChannel();
    downloader.postMessage({ kind: "link", port: port1 }, [port1]);
    if (kind === "connect") {
      // The decoders take their slots as they start, so the page carves them before it starts the downloader.
      if (config.pixels === "slots") config.slots = slotsFor(this.#meta) ?? undefined;
      refuseUnstartable(config);
      startAndDial(downloader, url, certHash, { ...config, fill: undefined, want: firstWant });
    }
    // The view worker's consumer hears nothing from a downloader that never ran, so the page ends the wait.
    return Promise.race([this.#call(kind, { port: port2, url, certHash, opts: config, issuedAt, sent: firstWant ?? [] }, [port2]), unstarted.promise]);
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

  paired() {
    this.#worker.postMessage({ kind: "paired" });
  }

  show(i) {
    this.current = (i + this.#n) % this.#n;
    this.#worker.postMessage({ kind: "show", i: this.current });
  }

  /** The current frame from the optimal-quality series' exact series, until the reader leaves it or calls `optimal`. */
  exact() {
    this.#worker.postMessage({ kind: "exact" });
  }

  optimal() {
    this.#worker.postMessage({ kind: "optimal" });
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

  metrics() {
    return this.#call("metrics");
  }

  /**
   * Cine on the view worker's own timer, the next frame due one period from now; a lab names its frame 0's time `t0`
   * and another tick `source`, or `posted` for the page's `tick`s: client/view/clock.js.
   */
  play(fps, t0 = now() - this.current * (1000 / fps), source = "timeout") {
    this.#playing = true;
    this.#worker.postMessage({ kind: "play", fps, t0, source });
  }

  tick(t, vsync) {
    this.#worker.postMessage({ kind: "tick", t, vsync });
  }

  pause() {
    this.#playing = false;
    this.#worker.postMessage({ kind: "pause" });
  }

  get playing() {
    return this.#playing;
  }

  /** Each paint of the cine since `play`: client/view/clock.js. */
  cine() {
    return this.#call("cine");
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
