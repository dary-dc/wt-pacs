/**
 * One try: frame 0 on a first session, the session left to end idle, then an ask of frame 1 that re-dials and twelve
 * reader steps in groups of 8 behind it, one every `step` ms. docs/client/evidence/a-run-waiting-on-a-dial.md
 */
const { decodedCount, wantOrder } = await import("/client/view/controller.js");
const q = new URLSearchParams(location.search);
const [STEP_MS, IDLE_MS, FRAME_BYTES] = ["step", "idle", "bytes"].map((k) => Number(q.get(k)));
const [FRAMES, GROUP] = [96, 8];
const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const at = () => performance.timeOrigin + performance.now();

const reads = [];
const dials = [];
const wire = [];
new BroadcastChannel("fill-cut").onmessage = ({ data }) => (({ read: reads, wire })[data.kind] ?? dials).push(data);
const posted = [];
const worker = new Worker(`/lab/redial-fill-once/worker-${q.get("arm")}.js`, { type: "module" });
worker.onmessage = ({ data }) => posted.push({ kind: data.kind, index: data.index, reason: data.reason, at: at() });
const until = async (ok, ms) => { for (const end = at() + ms; !ok() && at() < end; ) await sleep(10); return ok(); };
const got = (i) => posted.some((m) => m.kind === "frame" && m.index === i);

const cfg = await (await fetch("/wt/dev-transport.json")).json();
worker.postMessage({ kind: "start", config: { decode: false, decoders: 0, groupLength: GROUP, frameCount: FRAMES } });
worker.postMessage({ kind: "dial", url: cfg.wt_url, certHash: cfg.cert_sha256 });
await until(() => posted.some((m) => m.kind === "started"), 10_000);
worker.postMessage({ kind: "ask", index: 0 });
await until(() => got(0), 10_000);
await sleep(IDLE_MS + 1000);

const from = at();
worker.postMessage({ kind: "ask", index: 1 });
for (let c = 40; c < 52; c++) {
  await sleep(STEP_MS);
  const order = wantOrder(c, FRAMES, GROUP, 1);
  worker.postMessage({ kind: "want", indices: order, decodeFirst: decodedCount(order, 16, GROUP) });
}
const run = Array.from({ length: 16 }, (_, k) => 48 + k);
const served = await until(() => got(1) && run.every(got), 20_000);
let quietFrom = reads.length;
for (let n = 0; n < 40; n++) {
  await sleep(100);
  if (reads.length === quietFrom && at() - (reads.at(-1)?.at ?? 0) > 1000) break;
  quietFrom = reads.length;
}
const after = (e) => e.at >= from;
const frames = posted.filter((m) => m.kind === "frame" && after(m)).map((m) => m.index);
globalThis.__redial = {
  served,
  failed: posted.filter((m) => m.kind === "failed").length,
  firstFailure: posted.find((m) => m.kind === "failed")?.reason ?? null,
  dialsAfter: dials.filter((d) => d.kind === "dial" && after(d)).length,
  readBytes: reads.filter(after).reduce((s, r) => s + r.bytes, 0),
  neededBytes: new Set(frames).size * (FRAME_BYTES + 8),
  frames,
  wire: wire.filter(after).map((w) => w.index),
};
worker.terminate();
