import { attempt, echoPort, streamTiming, within } from "./common.js";

const params = new URLSearchParams(location.search);
const number = (name, fallback) => Number(params.get(name) ?? fallback);
const ROUNDS = number("rounds", 5);
const PACED_FRAMES = number("frames", 40);
const PACE_MS = number("pace", 940);
const FILL_FRAMES = number("fill", 130);
const FRAME_BYTES = 262_144;
const WS_MESSAGE_BYTES = 65_536;
const BUSY_MS = 10;
const CLOCK_SAMPLES = 30;
const PORT_WAIT_MS = 3000;

const probeApp = globalThis.probeApp;
const app = probeApp ? JSON.parse(probeApp.facts()) : null;
const echoUrl = app ? app.echoUrl : params.get("ws");
const sleep = (ms) => new Promise((r) => setTimeout(r, Math.max(0, ms)));

/** The app's clock against the page's: `appUs / 1000 - offsetMs` is page time, within `bracketMs / 2`. */
function clockOffset() {
  if (!probeApp) return null;
  let best = { bracketMs: Infinity, offsetMs: 0 };
  for (let i = 0; i < CLOCK_SAMPLES; i++) {
    const before = performance.now();
    const appUs = probeApp.nowUs();
    const after = performance.now();
    if (after - before < best.bracketMs) best = { bracketMs: after - before, offsetMs: appUs / 1000 - (before + after) / 2 };
  }
  return best;
}

/** Counts a link's arriving bytes into frames; `ask(n)` sends the text ask and resolves with `{ askedAt, doneAt }` a frame. */
function framer(name, send, messageBytes, busyMs = 0) {
  let bytes = 0, pending = null;
  const arrived = (n) => {
    bytes += n;
    while (pending && bytes >= FRAME_BYTES) {
      bytes -= FRAME_BYTES;
      pending.frames.push({ askedAt: pending.askedAt, doneAt: performance.now() });
      if (pending.frames.length === pending.count) { pending.resolve(pending.frames); pending = null; }
    }
  };
  const ask = (count) => new Promise((resolve, reject) => {
    pending = { count, frames: [], askedAt: performance.now(), resolve, reject };
    send(`${name} ${count} ${FRAME_BYTES} ${messageBytes} ${busyMs}`);
  });
  const fail = (error) => pending?.reject(error);
  return { name, ask, arrived, fail };
}

async function openSocket() {
  const socket = new WebSocket(echoUrl);
  socket.binaryType = "arraybuffer";
  await within(new Promise((resolve, reject) => {
    socket.onopen = resolve;
    socket.onclose = (e) => reject(new Error(`closed before open: code ${e.code}`));
  }), "open");
  return socket;
}

/** Opens the WebSocket once; when it cannot, says so on the page and leaves it out of the timed run. */
async function checkWebSocket(order, row) {
  if (!echoUrl) return order;
  const failed = await attempt(async () => (await openSocket()).close());
  row.webSocketOpened = failed ? failed.error : true;
  if (!failed) return order;
  const cleartext = app ? ` The app reports cleartext to 127.0.0.1 ${app.cleartextToLoopbackPermitted ? "permitted" : "refused"}.` : "";
  const warning = document.getElementById("warning");
  warning.textContent = `The WebSocket to ${echoUrl} did not open (${failed.error}), so this run leaves it out and times the other links.${cleartext}`;
  warning.hidden = false;
  return order.filter(([name]) => name !== "webSocket");
}

async function webSocketLink() {
  const socket = await openSocket();
  const link = framer("webSocket", (text) => socket.send(text), WS_MESSAGE_BYTES);
  socket.onmessage = (e) => link.arrived(e.data.byteLength);
  return { ...link, close: () => socket.close() };
}

function portLink(port) {
  const link = framer("messagePort", (text) => port.postMessage(text), FRAME_BYTES);
  port.onmessage = (e) => link.arrived(e.data.byteLength);
  return { ...link, close: () => { port.onmessage = null; } };
}

function replyProxyLink(name, busyMs) {
  const listener = globalThis.probeEcho;
  const link = framer(name, (text) => listener.postMessage(text), FRAME_BYTES, busyMs);
  listener.onmessage = (e) => link.arrived(e.data.byteLength);
  return { ...link, close: () => { listener.onmessage = null; } };
}

/** The app posts the shared buffer once, then a "frame" string for each frame it copied in. */
function sharedBufferLink() {
  const listener = globalThis.probeEcho;
  const link = framer("sharedBuffer", (text) => listener.postMessage(text), FRAME_BYTES);
  listener.onmessage = ({ data }) => {
    if (data === "frame") link.arrived(FRAME_BYTES);
    else if (typeof data === "string") link.fail(new Error(data));
  };
  return { ...link, close: () => { listener.onmessage = null; } };
}

/** One response a frame; its time runs from the `fetch` to the body's end, the request counted. */
function schemeLink() {
  const ask = async (count) => {
    const frames = [];
    for (let i = 0; i < count; i++) {
      const askedAt = performance.now();
      const body = await (await fetch(`/frame/${FRAME_BYTES}`, { cache: "no-store" })).arrayBuffer();
      if (body.byteLength !== FRAME_BYTES) throw new Error(`frame of ${body.byteLength} B`);
      frames.push({ askedAt, doneAt: performance.now() });
    }
    return frames;
  };
  return { name: "scheme", ask, close() {} };
}

const median = (xs) => { const s = [...xs].sort((a, b) => a - b); return s.length ? s[s.length >> 1] : null; };
const p90 = (xs) => { const s = [...xs].sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.floor(s.length * 0.9))] : null; };

/** Frame time: from the app's stamp of the frame (the scheme: from the `fetch`) to its last byte on the page, in ms. */
function frameMs(link, frame, stampUs, clock) {
  if (link.name === "scheme") return frame.doneAt - frame.askedAt;
  return clock && stampUs !== undefined ? frame.doneAt - (stampUs / 1000 - clock.offsetMs) : null;
}

const takeStamps = (name) => (probeApp ? JSON.parse(probeApp.stamps(name)) : []);

async function visit(open, round) {
  const link = await open();
  try {
    takeStamps(link.name);
    const clock = clockOffset();
    const cpu0 = probeApp?.cpuMs(), t0 = performance.now();
    const paced = [];
    for (let i = 0; i < PACED_FRAMES; i++) {
      const [frame] = await within(link.ask(1), `${link.name} frame`);
      paced.push(frame);
      await sleep(frame.askedAt + PACE_MS - performance.now());
    }
    const fill = await within(link.ask(FILL_FRAMES), `${link.name} fill`);
    const wallMs = performance.now() - t0, cpuMs = probeApp ? probeApp.cpuMs() - cpu0 : null;
    const stamps = takeStamps(link.name);
    return {
      link: link.name, round, clock, stamps: stamps.length, wallMs, appCpuMs: cpuMs,
      fillMs: fill.at(-1).doneAt - fill[0].askedAt,
      frameMs: paced.map((frame, i) => frameMs(link, frame, stamps[i], clock)),
      askToLastMs: paced.map((frame) => frame.doneAt - frame.askedAt),
    };
  } finally {
    link.close();
  }
}

async function links() {
  const port = app?.messagePortSupported === false ? null
    : await Promise.race([echoPort, sleep(PORT_WAIT_MS).then(() => null)]);
  const proxy = Boolean(globalThis.probeEcho);
  const shared = proxy && globalThis.crossOriginIsolated === true
    && (app ? app.features.WEB_MESSAGE_SHARED_ARRAY_BUFFER === true : params.has("shared"));
  return [
    echoUrl && ["webSocket", webSocketLink],
    ["scheme", schemeLink],
    proxy && ["replyProxy", () => replyProxyLink("replyProxy", 0)],
    proxy && ["replyProxyBusy", () => replyProxyLink("replyProxyBusy", BUSY_MS)],
    port && ["messagePort", () => portLink(port)],
    shared && ["sharedBuffer", sharedBufferLink],
  ].filter(Boolean);
}

function summary(visits) {
  const by = {};
  for (const v of visits.filter((v) => !v.error)) {
    const s = (by[v.link] ??= { frames: [], askToLast: [], fills: [], brackets: [], appCpuMs: 0 });
    s.frames.push(...v.frameMs.filter((ms) => ms !== null));
    s.askToLast.push(...v.askToLastMs);
    s.fills.push(v.fillMs);
    if (v.clock) s.brackets.push(v.clock.bracketMs);
    s.appCpuMs += v.appCpuMs ?? 0;
  }
  return Object.fromEntries(Object.entries(by).map(([link, s]) => [link, {
    frames: s.frames.length, frameMedianMs: median(s.frames), frameP90Ms: p90(s.frames), clockBracketMedianMs: median(s.brackets),
    askToLastMedianMs: median(s.askToLast), fills: s.fills.length, fillMedianMs: median(s.fills), fillP90Ms: p90(s.fills),
    appCpuMs: probeApp ? s.appCpuMs : null,
  }]));
}

async function main() {
  const row = {
    probe: "app-shell-probe links", at: new Date().toISOString(), userAgent: navigator.userAgent, location: location.href, app,
    crossOriginIsolated: globalThis.crossOriginIsolated === true,
    protocol: { rounds: ROUNDS, pacedFrames: PACED_FRAMES, paceMs: PACE_MS, fillFrames: FILL_FRAMES, frameBytes: FRAME_BYTES, busyMs: BUSY_MS },
    held: [], visits: [],
  };
  const order = await checkWebSocket(await links(), row);
  row.links = order.map(([name]) => name);
  for (let round = 0; round < ROUNDS; round++) {
    row.held.push(await attempt(() => within(streamTiming("/held/"), "held")));
    for (let i = 0; i < order.length; i++) {
      const [name, open] = order[(round + i) % order.length];
      document.getElementById("state").textContent = `round ${round + 1} of ${ROUNDS}: ${name}`;
      row.visits.push(await attempt(() => visit(open, round)).then((v) => (v.error ? { link: name, round, ...v } : v)));
    }
  }
  row.summary = summary(row.visits);
  return row;
}

const row = await main();
const text = JSON.stringify(row, null, 1);
document.getElementById("row").textContent = text;
document.getElementById("state").textContent = "done";
const save = document.getElementById("save");
if (probeApp) {
  save.hidden = false;
  save.onclick = () => { save.textContent = `Saved: ${probeApp.save(text)}`; };
  save.onclick();
}
const copy = document.getElementById("copy");
copy.hidden = false;
copy.onclick = () => navigator.clipboard.writeText(text).then(() => { copy.textContent = "Copied"; }, (e) => { copy.textContent = String(e); });
globalThis.probeRow = row;
