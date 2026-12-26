// The sending worker: an ask, then a frame of the viewer's size moved by transfer, every `everyMs`.
const FRAME_BYTES = 1_200_000;
const now = () => performance.timeOrigin + performance.now();
let out = null;

onmessage = async ({ data: m }) => {
  if (m.kind === "join") {
    if (m.port) out = m.port;
    else if (!m.nested) out = globalThis;
    else {
      out = new Worker(new URL("receiver.js", location.href));
      out.postMessage({ kind: "join" });
      out.onmessage = (e) => postMessage(e.data);
    }
    return;
  }
  for (let i = 0; i < m.count; i++) {
    await new Promise((r) => setTimeout(r, m.everyMs));
    out.postMessage({ kind: "ask", phase: m.phase, i, sent: now() });
    const bytes = new ArrayBuffer(FRAME_BYTES);
    out.postMessage({ kind: "frame", phase: m.phase, i, sent: now(), bytes }, [bytes]);
  }
  out.postMessage({ kind: "end", phase: m.phase });
};
