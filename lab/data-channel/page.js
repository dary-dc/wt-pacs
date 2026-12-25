/**
 * One data channel to the peer on the runner, asked for a frame at a time, its ICE restarted at each network change and
 * each send that throws: does the channel stay open across a switch. Read by handover.py as the session-survival page
 * is. docs/transport/evidence/data-channel-switch.md
 */
import { FRAME_BYTES, frameIndex, gathered, relay } from "./wire.js";

const q = new URLSearchParams(location.search);
const FILL = Number(q.get("fill") || 60);
const PACE = Number(q.get("pace") || 1000);
const ANSWERED_WITHIN_MS = 60000;
const signal = relay(q.get("signal") || `${location.protocol}//${location.hostname}:8793`);
const at = () => performance.timeOrigin + performance.now();
const id = crypto.randomUUID();
const logEl = document.getElementById("log");

const events = [];
const note = (what, more = {}) => {
  events.push({ at: Math.round(at()), what, ...more });
  logEl.textContent += `${what} ${JSON.stringify(more)}\n`;
};
const frames = [];
const failures = [];
const restarts = [];
const asked = new Map();
let issuedAt = 0;

const pc = new RTCPeerConnection();
const channel = pc.createDataChannel("frames", { ordered: true });
channel.binaryType = "arraybuffer";

let offers = 0;
async function negotiate() {
  const n = offers++;
  await pc.setLocalDescription();
  await gathered(pc, 3000);
  await signal.post(`/offer?pc=${id}&n=${n}`, pc.localDescription.sdp);
  note("offer", { n });
  for (;;) {
    const r = await signal.get(`/answer?pc=${id}&n=${n}`);
    if (r.status === 200) {
      await pc.setRemoteDescription({ type: "answer", sdp: await r.text() });
      note("answer", { n });
      return;
    }
    await new Promise((s) => setTimeout(s, 100));
  }
}
let negotiating = Promise.resolve();
pc.onnegotiationneeded = () => {
  negotiating = negotiating.then(negotiate).catch((e) => note("negotiation failed", { error: String(e?.message ?? e) }));
};

function restart(why) {
  restarts.push({ at: Math.round(at()), why });
  note("restart", { why });
  pc.restartIce();
}

navigator.connection?.addEventListener("change", () => {
  note("connection", { type: navigator.connection.type });
  restart("change");
});
pc.oniceconnectionstatechange = () => note("ice", { state: pc.iceConnectionState });
pc.onconnectionstatechange = () => note("connection state", { state: pc.connectionState });
for (const state of ["open", "closing", "close", "error"]) {
  channel.addEventListener(state, () => {
    note("channel", { state });
    if (state === "close") for (const i of [...asked.keys()]) fail(i, "channel closed");
  });
}

let pair = null;
setInterval(async () => {
  if (pc.connectionState === "closed") return;
  const stats = await pc.getStats();
  let selected = null;
  stats.forEach((s) => { if (s.type === "transport" && s.selectedCandidatePairId) selected = stats.get(s.selectedCandidatePairId); });
  if (!selected || selected.id === pair) return;
  pair = selected.id;
  const local = stats.get(selected.localCandidateId);
  const remote = stats.get(selected.remoteCandidateId);
  note("pair", { local: local?.candidateType, network: local?.networkType, remote: remote?.candidateType });
}, 250);

let finished = false;
function settle() {
  if (finished || frames.length + failures.length < FILL) return;
  finished = true;
  globalThis.__wtpacsResult = {
    variant: "datachannel", frames, failures, resumedAt: [], restarts, events, issuedAt, bytes: frames.length * FRAME_BYTES,
  };
  globalThis.__wtpacsDone = true;
  note("done", { frames: frames.length, failures: failures.length, restarts: restarts.length });
  pc.close();
}

function fail(i, reason) {
  const askedAt = asked.get(i);
  asked.delete(i);
  failures.push({ i, at: at(), askedAt, reason });
  settle();
}

channel.onmessage = (e) => {
  const i = frameIndex(e.data);
  if (!asked.has(i)) {
    note("not a frame asked for", { bytes: e.data.byteLength ?? e.data.length });
    return;
  }
  frames.push({ i, at: at(), askedAt: asked.get(i) });
  asked.delete(i);
  settle();
};

await new Promise((resolve) => channel.addEventListener("open", resolve, { once: true }));
globalThis.__wtpacsReady = true;
issuedAt = at();
for (let i = 0; i < FILL; i++) {
  asked.set(i, at());
  try {
    channel.send(String(i));
  } catch (e) {
    note("send failed", { i, error: String(e?.message ?? e) });
    restart("send failed");
    fail(i, "send failed");
  }
  await new Promise((r) => setTimeout(r, PACE));
}
setTimeout(() => { for (const i of [...asked.keys()]) fail(i, "not answered"); }, ANSWERED_WITHIN_MS);
