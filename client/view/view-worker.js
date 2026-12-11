/**
 * The view worker: the controller, the frame store and the paint module on one thread. The page sends intents and
 * hears events; decoded frames arrive here from the decoders and never reach it. docs/client/evidence/frame-store-owner.md §3, *Built*
 */
import { DownloaderClient } from "../transport/consumer.js";
import * as painter from "../paint/paint-worker.js";
import { now } from "./clock.js";
import { asPainted, Controller } from "./controller.js";

/** ms: progress reaches the page at most this often, and at once when the last frame arrives. */
const PROGRESS_MS = 100;
/** Epoch ms of this worker's start, for the lab's ledger: docs/client/evidence/view-worker-start.md §The view worker's start, timed. */
const boot = { viewEvaluated: now() };

let controller = null;
let downloader = null;
let lastPainted = null;
let progress = null;
let latest = null;
/** A lab's settle (client/paint/paint-worker.js) and the viewer check's module; none in the product. */
let settle;
let checks;
let cine = null;
/** `?play=element`: makes the source that takes the coded frames in place of the store, at the connect: element.js. */
let element = null;
/** Resolves once the paint module holds its WebGL2 context, made once the dial has gone: docs/client/evidence/frame-store-owner.md §3, *Proposed: the page dials*. */
const gl = Promise.withResolvers();
/** Steps on each play and pause, so a play whose clock is still loading starts no cine once overtaken. */
let cues = 0;

function emit(type, event) {
  if (type !== "progress") return void postMessage({ kind: "event", type, ...event });
  latest = event;
  if (event.have < event.total) return void (progress ??= setTimeout(flush, PROGRESS_MS));
  clearTimeout(progress);
  flush();
}

function flush() {
  progress = null;
  postMessage({ kind: "event", type: "progress", ...latest });
}

/** The store's frame objects are stable, so a frame painted again is the same object. */
function paint(frame, display, { read = false } = {}) {
  const same = frame === lastPainted;
  lastPainted = frame;
  const { width, height, dpr } = controller.size;
  const draw = () => painter.paint({ frame: frame && asPainted(frame.info), same, display, width: Math.round(width * dpr), height: Math.round(height * dpr), dpr, read, settle });
  return gl.ready ? draw() : gl.promise.then(draw);
}

function start({ canvas, meta, decode, keepMs, size, element: asked, lab = {} }) {
  boot.viewStart = now();
  controller = new Controller({ meta, decode, keepMs, paint, emit, size });
  if (asked) element = import("./element.js").then(({ ElementSource }) => (issuedAt) => new ElementSource({ meta, fps: asked.fps, emit, issuedAt, post: (handle) => postMessage({ kind: "handle", handle }, [handle]) }));
  settle = lab.settle;
  checks = lab.check && import(lab.check);
  gl.canvas = canvas;
}

function startPainter(canvas) {
  try {
    emit("renderer", { renderer: painter.start(canvas, (why) => emit("failed", { scope: "worker", reason: `painter: ${why}` })) });
  } catch (e) {
    emit("renderer", { error: e.message });
    emit("failed", { scope: "worker", reason: `painter: ${e.message}` });
  }
  boot.viewGl = now();
  gl.ready = true;
  gl.resolve();
}

/**
 * The first want rides the start. The page started and dialled the downloader already, `sent`
 * riding its start, and the store sends its want once linked if it differs. The store acks each frame the consumer
 * hands it.
 */
async function connect({ port, url, certHash, opts, issuedAt, sent }) {
  boot.viewConnect = now();
  downloader = port;
  controller.issuedAt = issuedAt;
  const { store } = controller;
  // The MediaSource is made here, after the connect, as our decoder is: protocol C's first picture, us-element.md §7.4.
  const source = element && (await element)(issuedAt);
  const want = source ? source.want() : store.want(controller.want(), controller.decodeFirst);
  const connecting = DownloaderClient.connect(url, certHash, {
    ...opts,
    want,
    decodeFirst: source ? 0 : store.askedDecoded,
    port,
    heldAcks: true,
    dialled: true,
    onFrame: (f) => (source ?? controller).take(f),
    onError: ({ frameIndex, reason, lost }) => (source ?? controller).refused(frameIndex, reason, lost),
  });
  // A task later, so the dial has been posted: connect posts it after a microtask.
  setTimeout(() => startPainter(gl.canvas));
  controller.client = await connecting;
  if (!source) store.link(controller.client, sent);
}

/** An optimal-quality series' exact series, on a downloader of its own: no fill, each frame asked when the reader asks it. */
async function connectExact({ port, url, certHash, opts }) {
  controller.exactClient = await DownloaderClient.connect(url, certHash, { ...opts, port });
}

/** The cine, on the clock `source` names: the product's on this worker's timer, a lab's on another. */
async function play({ fps, t0, source }) {
  const cue = pause();
  const { Cine } = await import("./clock.js");
  if (cue === cues) cine = new Cine({ fps, t0, source, show: (i) => controller.show(i) });
}

function pause() {
  cine?.stop();
  return ++cues;
}

const INTENTS = {
  start,
  play,
  tick: ({ t, vsync }) => cine?.tick(t, vsync),
  pause,
  show: ({ i }) => controller.show(i),
  exact: () => controller.showExact(),
  display: ({ display }) => controller.setDisplay(display),
  size: ({ size }) => controller.resize(size),
  trigger: () => [controller.client, controller.exactClient].forEach((c) => c?.check()),
};

/** `?play=element`, paused: slice `i` painted, from `frame` (the paused video's, transferred) unless its exact frame is held. */
async function cover({ i, frame }) {
  if (frame) {
    const { lumaOf } = await import("./element.js");
    controller.holdView(i, await lumaOf(frame).finally(() => frame.close()));
  }
  controller.show(i);
  await controller.repaint();
  return { held: controller.store.has(i) };
}

const CALLS = {
  connect,
  connectExact,
  cover,
  repaint: () => controller.repaint(),
  valueAt: ({ x, y }) => controller.valueAt(x, y),
  ledger: async ({ flip }) => {
    const l = await controller.ledger({ flip });
    return { ...l, boot: { ...boot, ...l.boot } };
  },
  cine: () => cine?.log ?? [],
  metrics: () => controller.metrics(),
  strip: () => controller.strip(),
  check: async ({ phase, args }) => (await checks)[phase]({ controller, port: downloader, ...args }),
  close: () => (controller.exactClient?.close(), controller.client.close()),
};

// Set after the paint module's own handler, which its import installed.
onmessage = async ({ data: m }) => {
  if (m.id === undefined) {
    return void (async () => INTENTS[m.kind](m))().catch((e) => emit("failed", { scope: "worker", reason: `${m.kind}: ${e?.message ?? e}` }));
  }
  try {
    postMessage({ kind: "reply", id: m.id, value: await CALLS[m.kind](m) });
  } catch (e) {
    postMessage({ kind: "reply", id: m.id, error: String(e?.message ?? e) });
  }
};
