// One round in Safari: dial, frame 0 by hash, then frames 1.. on the same session. docs/transport/evidence/safari-session.md §Protocol
const arm = new URLSearchParams(location.search).get("arm");
const MODULES = { wt: "/client/transport/ts/dist/session.js", ws: "/client/transport/ts/dist/ws-session.js" };
const out = { arm, ua: navigator.userAgent, secure: isSecureContext, webTransport: typeof WebTransport, frames: [] };

const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");

async function round() {
  if (!Object.hasOwn(MODULES, arm)) throw new Error(`arm ${JSON.stringify(arm)}: wt or ws`);
  const [transport, hashes] = await Promise.all(["run/transport.json", "run/hashes.json"].map((f) => fetch(f).then((r) => r.json())));
  const { TransportSession } = await import(MODULES[arm]);
  const t0 = performance.now();
  let session;
  try {
    session = await TransportSession.connect(transport.wt_url, "", { dialMs: 10_000, wsUrl: transport.ws_url });
  } catch (e) {
    out.dial = `${e.name}: ${e.message}`;
    return;
  }
  out.dial = "ready";
  out.dialMs = Math.round(performance.now() - t0);
  let delivered = 0;
  for (let i = 0; i < hashes.length; i++) {
    const asked = performance.now();
    try {
      const f = await session.requestFrame(i);
      delivered += f.bytes.length;
      const exact = hex(await crypto.subtle.digest("SHA-256", f.bytes)) === hashes[i];
      out.frames.push({ frame: i, bytes: f.bytes.length, exact, ms: Math.round(performance.now() - asked), delivered });
      if (!exact) break;
    } catch (e) {
      out.frames.push({ frame: i, error: `${e.name}: ${e.message}`, ms: Math.round(performance.now() - asked), delivered });
      break;
    }
  }
  session.close();
}

round().catch((e) => { out.error = `${e.name}: ${e.message}`; }).finally(() => {
  globalThis.roundResult = JSON.stringify(out);
  document.getElementById("out").textContent = JSON.stringify(out, null, 1);
});
