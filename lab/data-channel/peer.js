/**
 * The data channel's far end, in a browser on the runner: answers each offer the relay holds, a restart's included, and
 * sends frame `i` for each `i` asked. Its rows go to the relay's log. docs/transport/evidence/data-channel-switch.md
 */
import { frame, gathered, relay } from "./wire.js";

const q = new URLSearchParams(location.search);
const signal = relay(q.get("signal") || `${location.protocol}//${location.hostname}:8793`);
const row = (pc, what, more = {}) => signal.post("/log", JSON.stringify({ pc, what, ...more })).catch(() => {});
const peers = new Map();

function open(id) {
  const pc = new RTCPeerConnection();
  pc.oniceconnectionstatechange = () => row(id, "ice", { state: pc.iceConnectionState });
  pc.ondatachannel = ({ channel }) => {
    row(id, "channel", { state: "open" });
    channel.onclose = () => row(id, "channel", { state: "close" });
    channel.onmessage = (e) => channel.send(frame(Number(e.data)));
  };
  peers.set(id, pc);
  return pc;
}

async function answer({ pc: id, n, sdp }) {
  const pc = peers.get(id) || open(id);
  await pc.setRemoteDescription({ type: "offer", sdp });
  await pc.setLocalDescription();
  await gathered(pc, 3000);
  await signal.post(`/answer?pc=${id}&n=${n}`, pc.localDescription.sdp);
  row(id, "answer", { n });
}

let after = 0;
for (;;) {
  try {
    const offers = await (await signal.get(`/offers?after=${after}`)).json();
    after += offers.length;
    for (const o of offers) await answer(o).catch((e) => row(o.pc, "answer failed", { n: o.n, error: String(e) }));
  } catch (e) {
    row(null, "relay unreachable", { error: String(e) });
  }
  await new Promise((r) => setTimeout(r, 100));
}
