/**
 * One try: a warm frame on the session, then the measured frame, the path cut once the measured frame's
 * reads pass `cut` × its wire bytes. The client as it is re-dials and asks the frame again from its first byte.
 * claude/fill-cut-cost:docs/transport/evidence/fill-cut-cost.md
 */
const q = new URLSearchParams(location.search);
const { DownloaderClient } = await import("/client/transport/consumer.js");
const WARM = Number(q.get("warm"));
const FRAME = Number(q.get("frame"));
/** The frame's bytes on its stream: its own and the envelope head's 8 (docs/WIRE.md §The envelope). */
const WIRE_BYTES = Number(q.get("bytes")) + 8;
const CUT = Number(q.get("cut"));
const at = () => performance.timeOrigin + performance.now();

const events = [];
let measuring = false;
let measuredDial = 0;
let readBeforeCut = 0;
let cutAt = null;
new BroadcastChannel("fill-cut").onmessage = ({ data }) => {
  if (!measuring) return;
  events.push(data);
  if (data.kind !== "read" || cutAt !== null) return;
  measuredDial ||= data.dial;
  readBeforeCut += data.bytes;
  if (readBeforeCut >= CUT * WIRE_BYTES) {
    cutAt = at();
    globalThis.cutPath();
  }
};

const cfg = await (await fetch("/wt/dev-transport.json")).json();
const client = await DownloaderClient.connect(cfg.wt_url, cfg.cert_sha256, {
  port: new Worker("/lab/fill-cut/worker.js", { type: "module" }),
  decode: false,
  decoders: 0,
});
await client.requestFrame(WARM);
measuring = true;
const askedAt = at();
let failed = null;
await client.requestFrame(FRAME).catch((e) => { failed = String(e?.message ?? e); });
const arrivedAt = at();
// The worker's last reads can reach this channel after the frame reached the page.
await new Promise((ok) => setTimeout(ok, 300));
measuring = false;
globalThis.__fillCut = { askedAt, cutAt, arrivedAt, failed, wireBytes: WIRE_BYTES, events, resumedAt: (await client.telemetry()).resumedAt };
client.close();
