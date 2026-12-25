/** The view as the release's viewer.js uses it, held by the app under the page: no frame, decoder or socket here. docs/native/evidence/under-page-whole.md */
import { now } from "/client/view/clock.js";

/** What the app tells the page arrives as a JSON array of replies `{reply, value | error}` and events `{event, ...}`. */
function appLink() {
  const ios = globalThis.webkit?.messageHandlers?.appView;
  const android = globalThis.appViewLink;
  const send = ios ? (s) => ios.postMessage(s) : android ? (s) => android.postMessage(s) : (s) => globalThis.appViewStandIn.postMessage(s);
  const link = { send, receive: () => {} };
  globalThis.appView = { receive: (s) => link.receive(s) };
  if (!ios && android) android.onmessage = (e) => link.receive(e.data);
  return link;
}

/** Every message both ways, for the driver: `{t, way, kind, bytes, i}`. */
const log = [];
globalThis.appViewLog = log;
const count = (way, kind, bytes, m) => log.push({ t: now(), way, kind, bytes, i: m.i, ...(kind === "shown" && { quality: m.quality, differing: m.differing, painted: m.painted, exact: m.exact }) });

/** The events viewer.js hears; any other the app sends is counted, not passed on. */
const HEARD = new Set(["renderer", "progress", "shown", "withheld", "waiting", "failed"]);

export class View {
  current = 0;
  #n;
  #playing = false;
  #cine = null;
  #link;
  #emit;
  #canvas;
  #issuedAt = 0;
  #firstShownMs = null;
  #next = 0;
  #replies = new Map();
  #meta;
  #decode;
  #rectSent = "";

  static boot() {
    return appLink();
  }

  constructor(link, canvas, { meta, decode, size, emit }) {
    this.#n = meta.frameCount;
    this.#link = link;
    this.#emit = emit;
    this.#canvas = canvas;
    this.#meta = meta;
    this.#decode = decode;
    link.receive = (s) => this.#receive(s);
    this.#size = size;
    this.#follow();
    new ResizeObserver(() => this.#follow()).observe(canvas);
    queueMicrotask(() => emit("renderer", { renderer: "the app's" }));
  }

  #receive(s) {
    const messages = JSON.parse(s);
    for (const m of messages) {
      if (m.reply !== undefined) {
        count("received", "reply", JSON.stringify(m).length, m);
        const r = this.#replies.get(m.reply);
        this.#replies.delete(m.reply);
        if (m.error) r?.reject(new Error(m.error));
        else r?.resolve(m.value);
        continue;
      }
      count("received", m.event, JSON.stringify(m).length, m);
      if (!HEARD.has(m.event)) continue;
      if (m.event === "progress") {
        this.#emit("progress", { ...m.progress, at: now() });
        continue;
      }
      if (m.event === "shown") {
        if (this.#playing) this.current = m.i;
        m.drawnMs = now() - this.#issuedAt;
        this.#firstShownMs ??= m.drawnMs;
        m.firstShownMs = this.#firstShownMs;
      }
      this.#emit(m.event, m);
    }
  }

  #post(m) {
    const s = JSON.stringify(m);
    count("sent", m.kind, s.length, m);
    this.#link.send(s);
  }

  #call(kind, args = {}) {
    const id = this.#next++;
    return new Promise((resolve, reject) => {
      this.#replies.set(id, { resolve, reject });
      this.#post({ kind, id, ...args });
    });
  }

  #size;

  /** The picture's rectangle on the page, CSS px, sent whenever it has moved, so the app's view below follows it. */
  #follow() {
    const b = this.#canvas.getBoundingClientRect();
    const rect = { left: b.left, top: b.top, width: b.width, height: b.height, dpr: this.#size.dpr };
    const s = JSON.stringify(rect);
    if (s !== this.#rectSent) (this.#rectSent = s), this.#post({ kind: "size", rect });
  }

  connect(url, certHash, opts, issuedAt) {
    this.#issuedAt = issuedAt;
    this.#follow();
    return this.#call("connect", { url, cert: certHash, meta: this.#meta, decode: this.#decode });
  }

  join() {
    return Promise.reject(new Error("the app's view dials for itself: no link of the page's is joined"));
  }

  exactOnView({ digests }) {
    return this.#call("exactOnView", { digests });
  }

  show(i) {
    this.#follow();
    this.current = (i + this.#n) % this.#n;
    this.#post({ kind: "show", i: this.current });
  }

  exact() {
    this.#post({ kind: "exact" });
  }

  setDisplay(display) {
    this.#follow();
    this.#post({ kind: "display", display });
  }

  resize(size) {
    this.#size = size;
    this.#follow();
  }

  telemetry() {
    return this.#call("telemetry");
  }

  /** Cine on the page's clock, one show a period: the app paints what it is shown. */
  play(fps) {
    this.#playing = true;
    clearInterval(this.#cine);
    this.#cine = setInterval(() => this.#post({ kind: "show", i: (this.current = (this.current + 1) % this.#n) }), 1000 / fps);
  }

  pause() {
    this.#playing = false;
    clearInterval(this.#cine);
  }

  get playing() {
    return this.#playing;
  }

  close() {
    this.pause();
    this.#post({ kind: "close" });
  }
}
