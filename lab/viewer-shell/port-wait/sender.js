// The sending worker: turns of a message and the receiver's reply, timed in blocks on this worker's clock alone.
const FRAME_BYTES = 1_200_000;
let out = null;
let replied = null;
const onReply = ({ data: m }) => m.kind === "reply" && replied();

onmessage = async (e) => {
  const m = e.data;
  if (m.kind === "reply") return onReply(e);
  if (m.kind === "join") {
    if (m.port) out = m.port;
    else if (!m.nested) out = globalThis;
    else {
      out = new Worker(new URL("receiver.js", location.href));
      out.postMessage({ kind: "join" });
    }
    if (out !== globalThis) out.onmessage = onReply;
    return;
  }
  const blocks = { ask: [], frame: [] };
  for (const kind of ["ask", "frame"]) {
    for (let b = 0; b < m.blocks; b++) {
      const t0 = performance.now();
      for (let i = 0; i < m.turns / m.blocks; i++) {
        const back = new Promise((r) => (replied = r));
        if (kind === "ask") out.postMessage({ kind, i });
        else {
          const bytes = new ArrayBuffer(FRAME_BYTES);
          out.postMessage({ kind, i, bytes }, [bytes]);
        }
        await back;
      }
      blocks[kind].push(performance.now() - t0);
    }
  }
  postMessage({ kind: "report", phase: m.phase, blocks });
};
