/** The viewer's lab parameters, honoured only on a host that serves this file: client/README.md §The viewer */
import { now } from "../../client/view/clock.js";
import { WAYS } from "../../client/paint/paint-worker.js";
import { busyPage } from "../frame-clock/busy.js";
import { pageHooks } from "./hooks.js";
import { sawtooth, STEP_MS, waits } from "./trace.js";

/** The start's four settings, now the one start order: docs/adr/frame-path.md §3, *Proposed: the page dials*. */
const STARTS = ["pageDials", "viewWorkerFirst", "glAfterDial", "shortRuns"];

/** Settings SIMPLIFY-BUILD-SETTINGS removed: a lab arm naming one would time the default. docs/client/design.md §Settings */
const REMOVED = ["waitAhead", "span", "holdEveryOther", "refill", "openingAsk", "wireBuffers", "mixed"];

export function levers(q) {
  if (q.get("trace") && q.get("trace") !== "sawtooth") throw new Error(`refused: trace ${JSON.stringify(q.get("trace"))} — sawtooth`);
  const opts = q.get("opts") ? JSON.parse(q.get("opts")) : {};
  const removed = REMOVED.find((k) => k in opts);
  if (removed) throw new Error(`refused: ${removed} — removed from the product; its last commit is 014822c5e`);
  if ("digests" in opts && !(Array.isArray(opts.digests) && opts.digests.length)) throw new Error("refused: opts.digests — a list of the frames' digests; the frame check cannot be turned off");
  if ("pixels" in opts && opts.pixels !== "shared") throw new Error(`refused: pixels ${JSON.stringify(opts.pixels)} — "shared", the lab's old arm; transferred frames are the default`);
  if (opts.pixels === "shared" && !globalThis.crossOriginIsolated) throw new Error('refused: pixels "shared" on a page not cross-origin isolated — its frames are SharedArrayBuffers');
  const start = STARTS.find((k) => k in opts);
  if (start) throw new Error(`refused: ${start} — the one start order now, no setting`);
  for (const k of ["settle", "after"]) if (q.has(k) && !q.get("post")) throw new Error(`refused: ?${k} without ?post — the rig's`);
  const held = q.has("held") ? Number(q.get("held")) : undefined;
  if (held !== undefined && !(Number.isInteger(held) && held > 0)) throw new Error(`refused: held ${JSON.stringify(q.get("held"))} — the memory window in frames, a whole number over 0`);
  const paint = q.get("paint") ?? undefined;
  if (paint !== undefined && !WAYS.includes(paint)) throw new Error(`refused: paint ${JSON.stringify(paint)} — ${WAYS.join(", ")}`);
  const settle = q.get("settle") ?? "fence";
  if (!["fence", "read"].includes(settle)) throw new Error(`refused: settle ${JSON.stringify(settle)} — fence or read`);
  // docs/adr/frame-path.md §7: the page busy from here, and after the fill a cine of `cine` seconds.
  const spans = [];
  const tasks = q.get("busy") === "1" ? busyPage(spans) : [];
  const seconds = Number(q.get("cine") ?? 0);
  const lab = {
    opts,
    transport: q.get("wt") ? { wt_url: q.get("wt"), cert_sha256: q.get("hash") } : undefined,
    metadata: q.get("metadata") ?? undefined,
    held,
    paint,
    ...(q.get("post") && totalTime(q.get("post"), q.get("origin"), settle, opts, q.get("preset") === "on-demand" ? Number(q.get("after") ?? 0) : 0, Boolean(q.get("trace")), tasks, spans)),
    ...(seconds && { cine: cineOf(seconds * 1000) }),
    ...(q.get("trace") && { trace: { steps: sawtooth, everyMs: STEP_MS } }),
  };
  return { ...lab, hooks: pageHooks(q, lab) };
}

/**
 * The page's hooks for lab/av1/delivery/total-time/run.mjs: `hello` before the fill, then page.js's result shape.
 * On demand, frames 1 … `after` are stepped to one at a time once frame 0 is shown; under `traced`, the steps are the trace's.
 */
function totalTime(post, origin, settle, opts, after, traced, tasks, spans) {
  const send = (what, body) => fetch(`${post}${what}`, { method: "POST", body: body && JSON.stringify(body) });
  return {
    // The rig times "shown", so each paint waits for its draw: client/paint/README.md §When a paint has executed.
    settle: `/lab/paint-settle/${settle}.js`,
    steps: Array.from({ length: after }, (_, k) => k + 1),
    started: () => send("hello"),
    filled: () => send("filled"),
    async finished({ error, issuedAt, firstShownMs, fillMs, frames, errors, stats, stepped = [], cine, boot, mediaReads }) {
      if (error) return send("result", { error }).catch(() => {});
      // Each frame's digest is taken where the frame is held, so no pixel need reach the page: client/view/controller.js.
      const sha = Object.fromEntries(frames.map((f) => [f.i, f.sha]));
      const arrived = new Map(frames.map((f) => [f.i, f.page]));
      const byIndex = new Map(frames.map((f) => [f.i, f]));
      const asked = traced ? [] : stepped;
      send("result", { issuedAt: origin === "navigation" ? performance.timeOrigin : issuedAt, firstShown: issuedAt + firstShownMs, fillMs,
        mediaReads, fillReads: mediaReads,
        frames: asked.length ? [] : frames.map(({ i, page, lastByte, exact, painted }) => ({ i, page, lastByte, exact, painted })),
        failures: errors.map((reason) => ({ reason })), sha, previews: [], previewSha: {},
        after: asked.map(({ i, at }) => ({ i, ms: arrived.get(i) - at, screen: byIndex.get(i).painted - byIndex.get(i).decoded, handoff: byIndex.get(i).decoded })),
        tasks, spans, cine, resumes: stats.resumedAt.length, overWebSocket: stats.overWebSocket, checked: stats.exact, boot,
        ...(traced && { trace: waits(stepped, arrived), painted: waits(stepped, new Map(frames.filter((f) => f.painted).map((f) => [f.i, f.painted]))) }) }).catch(() => {});
    },
  };
}

/** Cine on the thread that holds the frames, the phase worker started with the page: docs/adr/frame-path.md §7 */
function cineOf(ms) {
  const phase = new Worker(new URL("../frame-clock/phase.js", import.meta.url));
  return ({ view, fps }) => cine({ view, fps, ms, phase });
}

async function cine({ view, fps, ms, phase }) {
  const heard = () => new Promise((r) => (phase.onmessage = ({ data }) => r(data)));
  const aligned = heard();
  phase.postMessage({ at: now() + 500 });
  const t0 = await aligned;
  view.play(fps, t0);
  await new Promise((r) => setTimeout(r, t0 + ms - now()));
  view.pause();
  const vsyncs = heard();
  phase.postMessage({});
  return { t0, ms, period: 1000 / fps, draws: await view.cine(), vsyncs: await vsyncs };
}
