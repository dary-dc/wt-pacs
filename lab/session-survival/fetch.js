/**
 * The fetch arm: the same reader as page.js, by plain GETs from S over whatever Chrome picks; rows in page.js's schema
 * plus each GET. docs/transport/evidence/h3-fetch.md §The rule for the phone's cells with S
 */
import { fetchRange } from "./fetch-range.js";

const q = new URLSearchParams(location.search);
const PACE = Number(q.get("pace") || 0);
const SERIES = q.get("series") || "usb_cine";
const TAG = q.get("tag") || String(Date.now());
const WARM = 3;
const GIVE_UP_MS = 600_000;

const at = () => performance.timeOrigin + performance.now();
const logEl = document.getElementById("log");
const log = (s) => { logEl.textContent += s + "\n"; };
performance.setResourceTimingBufferSize(100_000);

const cfg = await (await fetch("/wt/dev-transport.json")).json();
const base = `${q.get("s") || new URL(cfg.wt_url).origin}/h3/data/${SERIES}/`;
const gets = [];
// Not in the rows: the URL names the host.
const urls = new WeakMap();

/** Each GET carries the round's tag and its number, so the reader finds its line in nginx's access log. */
function ask(path, from, last, meta) {
  const row = { g: gets.length, path, from, ...meta, startedAt: at() };
  urls.set(row, `${base}${path}?tag=${TAG}&g=${row.g}`);
  gets.push(row);
  return Object.defineProperty(row, "response", {
    value: fetch(urls.get(row), { headers: { Range: `bytes=${from}-${last ?? ""}` }, cache: "no-store" }),
  });
}

function settled(row, outcome) {
  Object.assign(row, outcome, { endedAt: at() });
}

/** Resource Timing's entry is queued after the body ends, so read once the round is over; an errored GET may have none. */
async function protocols() {
  await new Promise((r) => setTimeout(r, 1000));
  for (const row of gets) row.protocol = performance.getEntriesByName(urls.get(row)).at(-1)?.nextHopProtocol ?? null;
}

const io = { fetch: ask, settled, now: at, sleep: (ms) => new Promise((r) => setTimeout(r, ms)) };

async function sha256(bytes) {
  const d = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
  return [...d].map((x) => x.toString(16).padStart(2, "0")).join("");
}

const manifestRow = ask("manifest.json", 0, null, { kind: "alt-svc" });
const manifest = await (await manifestRow.response).json();
settled(manifestRow, { ok: true });
for (let w = 0; w < WARM; w++) await fetchRange(io, "f/000", manifest.frames[0].length, { kind: "warm", i: 0 }, GIVE_UP_MS);

const FILL = Number(q.get("fill") || manifest.frameCount);
const frames = [];
const failures = [];
const sha = {};
const shaMismatch = [];

async function check(i, body) {
  sha[i] = await sha256(body);
  if (sha[i] !== manifest.frames[i].sha256) shaMismatch.push(i);
}

globalThis.__wtpacsReady = true;
const issuedAt = at();
if (PACE) {
  log(`fetch, one GET every ${PACE} ms for ${FILL} frames of ${SERIES}`);
  const pending = [];
  for (let i = 0; i < FILL; i++) {
    const askedAt = at();
    const path = `f/${String(i).padStart(3, "0")}`;
    pending.push(fetchRange(io, path, manifest.frames[i].length, { kind: "frame", i }, GIVE_UP_MS).then(
      async (body) => { frames.push({ i, at: at(), askedAt }); globalThis.__wtpacsFrames = frames.length; await check(i, body); },
      (e) => { failures.push({ i, at: at(), askedAt, reason: String(e.message) }); },
    ));
    await io.sleep(PACE);
  }
  await Promise.all(pending);
} else {
  log(`fetch, the fill of ${FILL} frames of ${SERIES} as one ranged GET`);
  const ends = manifest.frames.slice(0, FILL).map((f) => f.offset + f.length);
  const onBytes = (have) => {
    while (frames.length < ends.length && have >= ends[frames.length]) frames.push({ i: frames.length, at: at() });
    globalThis.__wtpacsFrames = frames.length;
  };
  try {
    const body = await fetchRange(io, "all", ends.at(-1), { kind: "fill" }, GIVE_UP_MS, onBytes);
    for (let i = 0; i < FILL; i++) await check(i, body.subarray(manifest.frames[i].offset, ends[i]));
  } catch (e) {
    failures.push({ i: frames.length, at: at(), reason: String(e.message) });
  }
}
await protocols();
const retriedAt = gets.filter((r) => r.retry).map((r) => r.startedAt);
globalThis.__wtpacsResult = {
  variant: "fetch", series: SERIES, tag: TAG, frames, failures, resumedAt: [], recycledAt: [], retriedAt, issuedAt, sha,
  shaMismatch, gets, spanMs: frames.length ? Math.round(Math.max(...frames.map((f) => f.at)) - issuedAt) : null,
};
globalThis.__wtpacsDone = true;
log(`done: ${frames.length}/${FILL} frames, ${failures.length} failures, ${retriedAt.length} retried GETs, ${shaMismatch.length} bad`);
