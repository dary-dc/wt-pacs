// node lab/net-client/h3-ask.test.mjs — S's arms of an ask during a fill and the fill's levers (h3/ask.js, h3-cells.mjs) on a
// fake link that sends bytes in the order they were asked: docs/transport/delivery-prior-art.md §8.2 (An ask during a fill), m8.
import { askAbort, askBeside, fillBy, stamper } from "./h3/ask.js";
import { askVoid, fillRequests, IN_FLIGHT, rangeParts } from "./h3-cells.mjs";

let failed = 0;
const check = (ok, what) => {
  if (!ok) {
    failed++;
    console.error(`FAIL ${what}`);
  }
};

const FRAME = 5000;
const frames = [...Array(16).keys()].map((i) => Uint8Array.from({ length: FRAME + i }, (_, k) => (i * 7 + k) % 251));
const all = new Uint8Array(frames.reduce((n, f) => n + f.length, 0));
const manifest = { frames: [] };
for (let i = 0, at = 0; i < frames.length; at += frames[i].length, i++) {
  all.set(frames[i], at);
  manifest.frames.push({ offset: at, length: frames[i].length });
}
const asked = Uint8Array.from({ length: 4000 }, (_, k) => k % 13);
const files = { "/all": all, "/f/040": asked, ...Object.fromEntries(frames.map((f, i) => [`/f/${String(i).padStart(3, "0")}`, f])) };

/** A link that sends 1 000 B a tick from the oldest unfinished response: a queue, where only an abort lets a later ask pass;
 *  `lag` chunks of an aborted body still arrive before its error. */
function fifoLink({ lag = 0 } = {}) {
  let t = 0;
  let active = 0;
  let mostActive = 0;
  const queue = [];
  const tick = () => new Promise((ok) => setImmediate(ok));
  async function pump() {
    while (queue.length) {
      const q = queue[0];
      if (q.lag === 0) {
        queue.shift();
        active--;
        q.controller.error(new DOMException("aborted", "AbortError"));
        continue;
      }
      if (q.lag > 0) q.lag--;
      const chunk = q.bytes.subarray(q.sent, q.sent + 1000);
      q.sent += chunk.byteLength;
      t++;
      q.controller.enqueue(chunk.slice());
      if (q.sent >= q.bytes.byteLength) {
        q.controller.close();
        queue.shift();
        active--;
      }
      await tick();
    }
    pumping = null;
  }
  let pumping = null;
  const io = {
    now: () => t,
    sleep: async (ms) => {
      for (const until = t + ms; t < until;) await tick();
    },
    fetch: async (url, init = {}) => {
      const whole = files[url];
      const m = init.headers?.Range?.match(/^bytes=(\d+)-(\d+)$/);
      const bytes = m ? whole.subarray(Number(m[1]), Number(m[2]) + 1) : whole;
      let entry;
      const body = new ReadableStream({ start: (controller) => (entry = { bytes, sent: 0, controller, lag: -1 }) });
      queue.push(entry);
      active++;
      mostActive = Math.max(mostActive, active);
      init.signal?.addEventListener("abort", () => {
        const k = queue.indexOf(entry);
        if (k < 0) return;
        if (lag) return void (entry.lag = lag);
        queue.splice(k, 1);
        active--;
        entry.controller.error(new DOMException("aborted", "AbortError"));
      });
      pumping ??= pump();
      await tick();
      const contentRange = m ? `bytes ${m[1]}-${m[2]}/${whole.byteLength}` : null;
      return { status: m ? 206 : 200, ok: true, body, headers: { get: (h) => (h === "Content-Range" ? contentRange : null) } };
    },
    get mostActive() {
      return mostActive;
    },
  };
  return io;
}

const same = (a, b) => a.byteLength === b.byteLength && a.every((x, k) => x === b[k]);
const parts = rangeParts(manifest, 0, 15);
const fill = { url: "/all", from: 0, ends: parts.map((p) => p.end) };

// A stamp lands when the running count passes a frame's end, never before.
{
  let t = 0;
  const s = stamper([10, 25], () => t);
  t = 1, s.add(9);
  t = 2, s.add(1);
  t = 3, s.add(14);
  t = 4, s.add(1);
  check(JSON.stringify(s.stamps) === "[2,4]" && s.have === 25, "stamper: a frame is in hand at its last byte");
}

// m8: on a queue, S-abort's asked frame lands before the aborted fill's frame 15, no byte of the aborted body is read after
// the abort, the rest is asked from the first byte not read, and the stitched body is the fill's bytes.
{
  const r = await askAbort(fifoLink(), fill, "/f/040", 20);
  check(r.asked.at < r.stamps[15], `S-abort: frame 40 (at ${r.asked.at}) before the fill's frame 15 (at ${r.stamps[15]})`);
  check(r.lateBytes === 0, `S-abort: ${r.lateBytes} B read after the abort`);
  check(same(r.body, all) && r.stamps.length === 16, "S-abort: the fill's bytes, stitched across the abort, are the file's");
  check(same(r.asked.body, asked), "S-abort: the asked frame's bytes");
  check(r.rest && r.rest.from > 0 && r.rest.from < all.byteLength && r.rest.to === all.byteLength - 1, "S-abort: the rest from where the fill stopped");
  check(askVoid({ ...r, endedBeforeAsk: false }) === null, "askVoid: a clean S-abort passes");
}

// A browser may hand over bytes of the aborted body after abort(): they are counted, which voids the check, and never kept.
{
  const r = await askAbort(fifoLink({ lag: 2 }), fill, "/f/040", 20);
  check(r.lateBytes === 2000, `S-abort: ${r.lateBytes} B after the abort counted, not 2000`);
  check(same(r.body, all), "S-abort: late bytes of the aborted body never enter the fill");
  check(/read after the abort/.test(askVoid({ ...r, endedBeforeAsk: false })), "askVoid: the lagging abort is void");
}

// S-beside asks without aborting: on a queue its frame waits for the whole fill, and both bodies are whole.
{
  const r = await askBeside(fifoLink(), fill, "/f/040", 20);
  check(r.asked.at > r.stamps[15], "S-beside: on a queue the asked frame lands after the fill");
  check(same(r.body, all) && same(r.asked.body, asked) && !r.endedBeforeAsk, "S-beside: both bodies whole");
}

// An ask that comes after the fill has ended is recorded so, and voids the check.
{
  const r = await askBeside(fifoLink(), fill, "/f/040", 500);
  check(r.endedBeforeAsk && /ended before the ask/.test(askVoid(r)), "askVoid: the fill ended before the ask");
}
check(/read after the abort/.test(askVoid({ lateBytes: 3 })), "askVoid: a byte after the abort is void");
check(/answered 200/.test(askVoid({ lateBytes: 0, rest: { status: 200, from: 5, to: 9, contentRange: "bytes 5-9/10" } })), "askVoid: the rest not a 206");
check(/answered 206/.test(askVoid({ lateBytes: 0, rest: { status: 206, from: 5, to: 9, contentRange: "bytes 4-9/10" } })), "askVoid: the rest from another byte");
// W's `rest` is the first frame it re-asks, a number, never a response: H3-ASK-FILL-RUN voided every W check on it.
check([0, 1, 16, null].every((rest) => askVoid({ endedBeforeAsk: false, rest }) === null), "askVoid: W's re-asked frame, or S with nothing left, is no rest answer");

check(JSON.stringify(IN_FLIGHT) === JSON.stringify({ Sf: 16, K1: 1, K4: 4, g4: 4 }), "the protocol's requests in flight");

// K1, K4 and Sf hold at most K requests in flight, g4 four ranges of four frames; every frame's bytes come back.
for (const arm of ["K1", "K4", "Sf", "g4"]) {
  const link = fifoLink();
  const requests = fillRequests(arm, manifest, (i) => `/f/${String(i).padStart(3, "0")}`, "/all");
  const r = await fillBy(link, requests, IN_FLIGHT[arm]);
  check(r.mostInFlight === IN_FLIGHT[arm] && link.mostActive === IN_FLIGHT[arm], `${arm}: ${link.mostActive} requests in flight, not ${IN_FLIGHT[arm]}`);
  const bytes = requests.flatMap((q, j) => q.frames.map((p) => r.out[j].body.subarray(p.start, p.end)));
  check(bytes.length === 16 && bytes.every((b, i) => same(b, frames[i])), `${arm}: every frame's bytes`);
  check(r.out.every((o, j) => o.stamps.length === requests[j].ends.length), `${arm}: every frame stamped`);
}
check(fillRequests("g4", manifest, null, "/all").map((q) => q.range.join("-")).join(" ") ===
  [0, 4, 8, 12].map((g) => `${manifest.frames[g].offset}-${manifest.frames[g + 3].offset + manifest.frames[g + 3].length - 1}`).join(" "),
  "g4: four ranges of four frames of the whole file");

console.log(failed ? `${failed} failing` : "h3 ask during a fill and the fill's levers: every claim holds");
process.exit(failed ? 1 : 0);
