// The viewer's lab levers: what reaches run.mjs's result. lab/viewer/levers.js
import { levers } from "./levers.js";

let failed = 0;
const check = (ok, what) => {
  if (!ok) failed += 1;
  console.log(`${ok ? "ok" : "FAIL"}: ${what}`);
};

const posted = [];
globalThis.fetch = async (url, { body }) => posted.push({ url, body: body && JSON.parse(body) });
const lab = (query) => levers(new URLSearchParams({ post: "http://rig/", ...query }));
const finished = async (l, extra) => {
  posted.length = 0;
  await l.finished({ issuedAt: 1000, firstShownMs: 5, frames: [], errors: [], stats: { resumedAt: [], exact: {} }, ...extra });
  return posted.find((p) => p.url === "http://rig/result").body;
};
const frame = (i, page, mediaReads) => ({ i, page, lastByte: page - 1, mediaReads, exact: true, sha: `s${i}` });

/** The result carries the controller's fill time and the session's reads at the last frame. */
async function aFillCarriesItsTimeAndReads() {
  const frames = [frame(0, 10, 4), frame(2, 20, 9), frame(1, 30, 15), frame(3, 40, 21)];
  const empty = await finished(lab({ opts: "{}" }), { fillMs: 123.4, frames });
  check(empty.fillMs === 123.4 && empty.mediaReads === 21 && empty.fillReads === 21, `an empty store: fill ${empty.fillMs} ms, reads ${empty.mediaReads}, the fill's ${empty.fillReads}`);
  check(empty.frames.length === 4 && empty.after.length === 0, `a fill reports its frames, no steps (${empty.frames.length}, ${empty.after.length})`);
}
await aFillCarriesItsTimeAndReads();

/** On demand, the steps are frames 1 … after, each timed from its step to its frame held, with its hand-off; no fill frame is reported. */
async function onDemandStepsAreTimed() {
  const l = lab({ opts: "{}", fill: "0", after: "3" });
  check(l.steps.join() === "1,2,3", `the steps (${l.steps})`);
  const frames = [frame(0, 10, 2), frame(1, 120, 4), frame(2, 260, 6), frame(3, 300, 8)];
  const r = await finished(l, { fillMs: null, frames, stepped: [{ i: 1, at: 100 }, { i: 2, at: 200 }, { i: 3, at: 290 }] });
  check(r.after.map((a) => `${a.i}:${a.ms}`).join() === "1:20,2:60,3:10", `each step timed from its own step (${JSON.stringify(r.after)})`);
  check(r.frames.length === 0 && r.sha[3] === "s3", `no fill frames, every digest (${r.frames.length}, ${Object.keys(r.sha)})`);
  const timed = await finished(l, { fillMs: null, frames: frames.map((f) => ({ ...f, decoded: f.page + 2, painted: f.page + 7 })), stepped: [{ i: 2, at: 200 }] });
  check(timed.after[0].handoff === 262 && timed.after[0].screen === 5 && Array.isArray(timed.spans), `each step's hand-off, on the spans' clock (${JSON.stringify(timed.after)}, ${timed.spans})`);
  check(lab({ opts: "{}", after: "3" }).steps.length === 0, "a fill takes no steps, whatever --asks-after says");
}
await onDemandStepsAreTimed();

/** The start's four settings are refused by name, being the one start order now. */
function settingsTheViewCannotHonourAreRefused() {
  const refusal = (query) => {
    try {
      levers(new URLSearchParams(query));
      return null;
    } catch (e) {
      return e.message;
    }
  };
  for (const [query, said] of [
    [{ opts: JSON.stringify({ waitAhead: 4 }) }, "refused: waitAhead — removed from the product; its last commit is 014822c5e"],
    [{ opts: JSON.stringify({ refill: "ask" }) }, "refused: refill — removed from the product; its last commit is 014822c5e"],
    [{ opts: JSON.stringify({ pageDials: true }) }, "refused: pageDials — the one start order now, no setting"],
    [{ opts: JSON.stringify({ viewWorkerFirst: false }) }, "refused: viewWorkerFirst — the one start order now, no setting"],
    [{ opts: JSON.stringify({ glAfterDial: true }) }, "refused: glAfterDial — the one start order now, no setting"],
    [{ opts: JSON.stringify({ shortRuns: true }) }, "refused: shortRuns — the one start order now, no setting"],
    [{ opts: JSON.stringify({ pixels: "transfer" }) }, 'refused: pixels "transfer" — "shared", the lab\'s old arm; transferred frames are the default'],
  ]) check(refusal(query) === said, `${JSON.stringify(query)}: ${refusal(query)}`);
  check(refusal({ opts: JSON.stringify({ pixels: "shared" }) }) === null, "pixels shared taken");
}
settingsTheViewCannotHonourAreRefused();

/** A lab URL may hand the page other digests, as the rig's digest mutant does, but never turn the frame check off. */
function theFrameCheckStaysOn() {
  for (const digests of [null, false, {}, "", []]) {
    let refused = null;
    try {
      levers(new URLSearchParams({ opts: JSON.stringify({ digests }) }));
    } catch (e) {
      refused = e.message;
    }
    check(refused === "refused: opts.digests — a list of the frames' digests; the frame check cannot be turned off", `digests ${JSON.stringify(digests)}: ${refused}`);
  }
  check(levers(new URLSearchParams({ opts: JSON.stringify({ digests: ["00", "01"] }) })).opts.digests.length === 2, "a list of digests taken");
}
theFrameCheckStaysOn();

/** The rig's paint settles by a fence unless a visit names the read; anything else is refused, and a page without the rig has none. */
function theRigsSettle() {
  check(lab({}).settle === "fence", `the rig's settle by default: ${lab({}).settle}`);
  check(lab({ settle: "read" }).settle === "read", `settle read: ${lab({ settle: "read" }).settle}`);
  let said = null;
  try {
    lab({ settle: "finish" });
  } catch (e) {
    said = e.message;
  }
  check(said === 'refused: settle "finish" — fence or read', `settle finish: ${said}`);
  check(levers(new URLSearchParams({})).settle === undefined, "no rig, no settle");
  for (const query of [{ settle: "read" }, { fill: "0", after: "3" }]) {
    let refused = null;
    try {
      levers(new URLSearchParams(query));
    } catch (e) {
      refused = e.message;
    }
    check(refused === `refused: ?${Object.keys(query).at(-1)} without ?post — the rig's`, `${JSON.stringify(query)} without the rig: ${refused}`);
  }
}
theRigsSettle();

/** The exact downloader's options from `?exactOpts`: a lab key passes, any other key is refused (an `Object.prototype` name too), none is `{}`. */
function theExactDownloadersLabKeys() {
  check(JSON.stringify(levers(new URLSearchParams({})).exactOpts) === "{}", "no exactOpts, none");
  const passed = levers(new URLSearchParams({ exactOpts: JSON.stringify({ decodersAtStart: false }) })).exactOpts;
  check(passed.decodersAtStart === false, `decodersAtStart passed: ${JSON.stringify(passed)}`);
  for (const key of ["decoders", "groupLength", "nonsense", "toString", "__proto__"]) {
    let said = null;
    try {
      levers(new URLSearchParams({ exactOpts: JSON.stringify({ [key]: 1 }) }));
    } catch (e) {
      said = e.message;
    }
    check(said === `refused: exactOpts.${key} — the exact downloader's lab keys only`, `exactOpts.${key}: ${said}`);
  }
}
theExactDownloadersLabKeys();

console.log(failed ? `${failed} failed` : "levers: a fill's time and reads, steps on demand, the refusals, the settle: ok");
process.exit(failed ? 1 : 0);
