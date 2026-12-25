/**
 * One arm's fills of the series through the shipped downloader, until `bytes` have arrived; the result in
 * `globalThis.__linkCost`. docs/app/evidence/link-total-cost.md §The consumer
 *   ?arm=wt|ws|port|shared|journal|scheme&decode=0|1&bytes=N; then ASKS frames asked one at a time, each after a pause
 *   (docs/native/evidence/ring-fewer-notices.md §What is read)
 */
import { DownloaderClient } from "/client/transport/consumer.js";
import { built } from "/client/decode/wasm-glue.js";

const q = new URLSearchParams(location.search);
const ARM = q.get("arm");
const DECODE = q.get("decode") === "1";
const TARGET = Number(q.get("bytes") ?? 2 ** 30);
const SESSIONS = {
  wt: "/client/transport/ts/dist/session.js",
  ws: "/client/transport/ts/dist/ws-session.js",
  port: "/client/transport/ts/dist/app-session.js",
  shared: "/client/transport/ts/dist/app-session.js",
  journal: "/client/transport/ts/dist/app-session.js",
  scheme: "/client/transport/ts/dist/app-session.js",
};
/** No frame for this long ends the visit by name, rather than at the harness's deadline. */
const STALL_MS = 60_000;
/** Idle before the first ask and after the last frame, over two of the sampler's periods: the fills' window is bracketed. */
const IDLE_MS = 6000;
const idle = () => new Promise((r) => setTimeout(r, IDLE_MS));
const ASKS = 20;
/** Long enough for every link's reader to have gone to sleep before the ask. */
const ASK_PAUSE_MS = 300;
const at = () => performance.timeOrigin + performance.now();
const status = (s) => (document.getElementById("status").textContent = s);

async function main() {
  if (!(ARM in SESSIONS)) throw new Error(`refused: arm ${JSON.stringify(ARM)} — ${Object.keys(SESSIONS).join(", ")}`);
  const t = await (await fetch("/wt/dev-transport.json")).json();
  const meta = await (await fetch("/series/metadata")).json();
  const n = meta.frameCount;
  // No fallback: an arm that cannot dial its own link fails rather than timing another.
  const wsUrl = { wt: undefined, ws: t.ws_url, port: "port:", shared: "port:", journal: "port:", scheme: "viewer://app/carrier" }[ARM];
  const worker = new Worker("/client/transport/downloader.js", { type: "module" });
  if (ARM === "port" || ARM === "shared" || ARM === "journal") {
    const app = await globalThis.viewerApp;
    worker.postMessage({ kind: "app", app }, [app.port]);
  }
  const failures = [];
  const dialAt = at();
  const client = await DownloaderClient.connect(t.wt_url, t.cert_sha256, {
    port: worker,
    transport: SESSIONS[ARM],
    wsUrl,
    decode: DECODE,
    ...(DECODE ? { decoder: await built("openjph"), digests: meta.digests?.frames } : { decoders: 0 }),
    onFrame: () => {},
    onError: (e) => failures.push(e),
  });
  const dialMs = Math.round(at() - dialAt);
  const fills = [];
  await idle();
  const startedAt = Math.round(at());
  let bytes = 0;
  let stalled = null;
  while (bytes < TARGET && failures.length === 0 && !stalled) {
    const t0 = at();
    let fillBytes = 0;
    let got = 0;
    let lastAt = t0;
    const fill = Promise.all(
      Array.from({ length: n }, (_, i) =>
        client.requestFrame(i).then(
          (f) => void ((fillBytes += f.info.wireBytes), (got += 1), (lastAt = at())),
          (e) => void failures.push({ frameIndex: i, reason: String(e?.message ?? e) }),
        ),
      ),
    );
    let watch;
    const stall = new Promise((r) => {
      watch = setInterval(() => {
        if (at() - lastAt < STALL_MS) return;
        stalled = { fill: fills.length + 1, got, of: n, sinceMs: Math.round(at() - lastAt) };
        r();
      }, 1000);
    });
    await Promise.race([fill, stall]);
    clearInterval(watch);
    bytes += fillBytes;
    fills.push({ ms: Math.round(at() - t0), bytes: fillBytes, ...(stalled && { got }) });
    status(`${ARM} decode ${DECODE}: ${fills.length} fills, ${bytes} B`);
  }
  if (stalled) return { arm: ARM, decode: DECODE, error: `stalled: ${JSON.stringify(stalled)}`, fills, bytes };
  const endedAt = Math.round(at());
  const asks = [];
  for (let k = 0; k < ASKS && failures.length === 0; k++) {
    await new Promise((r) => setTimeout(r, ASK_PAUSE_MS));
    const t0 = at();
    const f = await client.requestFrame((k * 7) % n);
    asks.push({ at: Math.round(t0 * 1000) / 1000, ms: Math.round((at() - t0) * 10) / 10, bytes: f.info.wireBytes });
  }
  const stats = client.stats();
  await idle();
  client.close();
  return {
    arm: ARM, decode: DECODE, frames: n, bytes, startedAt, endedAt, fills, asks, asksWanted: ASKS, failures: failures.slice(0, 5), failed: failures.length,
    exact: stats.exact, overWebSocket: stats.overWebSocket, dialMs,
    isolated: globalThis.crossOriginIsolated, userAgent: navigator.userAgent,
  };
}

main().then(
  (r) => { globalThis.__linkCost = r; status(`done: ${JSON.stringify(r).slice(0, 200)}`); },
  (e) => { globalThis.__linkCost = { arm: ARM, decode: DECODE, error: String(e?.message ?? e) }; status(`failed: ${e}`); },
);
