/**
 * One arm's fills of the series through the shipped downloader, until `bytes` have arrived; the result in
 * `globalThis.__linkCost`. docs/app/evidence/link-total-cost.md §The consumer
 *   ?arm=wt|ws|port|shared|scheme&decode=0|1&bytes=N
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
  scheme: "/client/transport/ts/dist/app-session.js",
};
const at = () => performance.timeOrigin + performance.now();
const status = (s) => (document.getElementById("status").textContent = s);

async function main() {
  if (!(ARM in SESSIONS)) throw new Error(`refused: arm ${JSON.stringify(ARM)} — ${Object.keys(SESSIONS).join(", ")}`);
  const t = await (await fetch("/wt/dev-transport.json")).json();
  const meta = await (await fetch("/series/metadata")).json();
  const n = meta.frameCount;
  // No fallback: an arm that cannot dial its own link fails rather than timing another.
  const wsUrl = { wt: undefined, ws: t.ws_url, port: "port:", shared: "port:", scheme: "viewer://app/carrier" }[ARM];
  const worker = new Worker("/client/transport/downloader.js", { type: "module" });
  if (ARM === "port" || ARM === "shared") {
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
  const startedAt = Math.round(at());
  let bytes = 0;
  while (bytes < TARGET && failures.length === 0) {
    const t0 = at();
    let fillBytes = 0;
    await Promise.all(
      Array.from({ length: n }, (_, i) =>
        client.requestFrame(i).then(
          (f) => void (fillBytes += f.info.wireBytes),
          (e) => void failures.push({ frameIndex: i, reason: String(e?.message ?? e) }),
        ),
      ),
    );
    bytes += fillBytes;
    fills.push({ ms: Math.round(at() - t0), bytes: fillBytes });
    status(`${ARM} decode ${DECODE}: ${fills.length} fills, ${bytes} B`);
  }
  const endedAt = Math.round(at());
  const stats = client.stats();
  const telemetry = await client.telemetry();
  client.close();
  return {
    arm: ARM, decode: DECODE, frames: n, bytes, startedAt, endedAt, fills, failures: failures.slice(0, 5), failed: failures.length,
    exact: stats.exact, overWebSocket: stats.overWebSocket, dialMs,
    link: telemetry.link, isolated: globalThis.crossOriginIsolated, userAgent: navigator.userAgent,
  };
}

main().then(
  (r) => { globalThis.__linkCost = r; status(`done: ${JSON.stringify(r).slice(0, 200)}`); },
  (e) => { globalThis.__linkCost = { arm: ARM, decode: DECODE, error: String(e?.message ?? e) }; status(`failed: ${e}`); },
);
