// round.py's plan for next-round.md's cells 1–3: roundOrder()'s loads, each on its page and the servers behind it.
//   node lab/devices/round_plan.mjs DIR RUN --dial ADDR [--views V1,V2] [--quick] [--rounds N] [--pairs N] [--bench-reps N] [--drag-pairs N] [--store-rounds N] [--cells 3,W,M,S | D]
// DIR as scripts/demo-series.sh wrote it; RUN gets plan.json, the transport files and the beacon. lab/devices/README.md §The round
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { memoryWindow } from "../../client/view/controller.js";
import { order } from "../order.mjs";
import { BENCH, SERIES, heldFrames, roundOrder } from "./round.mjs";

const ROOT = new URL("../..", import.meta.url).pathname;
/** QUIC ports: each view, then its exact series; page ports: each view's pair, then its exact series alone. */
const QUIC = [[4433, 4434], [4435, 4436]];
const PAGE = [[8765, 8767], [8766, 8768]];
export const PAGE_PORTS = PAGE.flat();
/** s: next-round.md §6's budgets of loads' own time; the gap between loads, §6. */
const BUDGETS = { 1: 600, 2: 2100, 3: 5400, D: 5400, W: 1800, S: 900 };
const QUICK = { rounds: 2, pairs: 2, benchReps: 1, steps: 3, cineS: 2, gapS: 1 };
const COUNT_FLAGS = { "--rounds": "rounds", "--pairs": "pairs", "--bench-reps": "benchReps", "--drag-pairs": "dragPairs", "--store-rounds": "storeRounds" };
/** Round 2's pairs, sized from round 1's spread: docs/phone-rows/round-2.md §Sizes */
const ROUND2 = { pairs: 32, dragPairs: 16, storeRounds: 6 };
/** The view worker's one start order, run_check.sh's "the start's fix": docs/decisions/view-target.md item 2. */
const START_FIX = encodeURIComponent(JSON.stringify({ pageDials: true, viewWorkerFirst: true, glAfterDial: true, shortRuns: true }));

/** roundOrder()'s counts from the command line; each flag absent leaves the protocol's (or --quick's) count. */
export function countsOf(args) {
  const counts = {};
  for (const [flag, key] of Object.entries(COUNT_FLAGS)) {
    if (!args.includes(flag)) continue;
    const value = args[args.indexOf(flag) + 1];
    if (!/^[1-9][0-9]*$/.test(value ?? "")) throw new Error(`${flag} needs a positive integer, got ${JSON.stringify(value)}`);
    counts[key] = Number(value);
  }
  return counts;
}

const pageOf = ({ series, arm, view }) => {
  const port = PAGE[series === SERIES[1] ? 1 : 0][arm === "B" || series === BENCH.series.htj2k ? 1 : 0];
  return `http://127.0.0.1:${port}/?overlay=1&view=${view}&beacon=cubic-restart`;
};

/** roundOrder()'s loads, each on its page; `counts` over --quick's over the protocol's. */
export async function roundLoads({ quick = false, counts = {} } = {}) {
  return (await roundOrder({ ...(quick && QUICK), ...counts })).map((load) => ({
    ...load, url: pageOf(load), ...(quick && load.seq && { steps: QUICK.steps, cineS: QUICK.cineS }),
  }));
}

/** Cell M, eight loads on one renderer, each view at the default window and twice it, stepping within what it holds: docs/phone-rows/round-2.md */
export function memoryCell(series, meta) {
  const w = memoryWindow(meta);
  const arms = [["worker", w], ["worker", 2 * w], ["page", 2 * w], ["page", w]];
  return [...arms, ...arms].map(([view, budget], k) => (
    { cell: "M", arm: `${view} ${budget}`, view, series, budget, seq: "view", steps: Math.min(20, Math.floor((heldFrames(meta, budget) - 1) / 2)), counted: true, ...(k && { sameRenderer: true }) }
  ));
}

/** Cell W: window and level dragged during the fill, `pairs` ABBA pairs of the two views on `series`: docs/phone-rows/round-2.md */
export function dragCell(series, pairs) {
  return Array.from({ length: pairs }, (_, p) => (p % 2 ? ["worker", "page"] : ["page", "worker"]))
    .flatMap((views, p) => views.map((view) => ({ cell: "W", arm: view, view, series, pair: p, seq: "drag", counted: true })));
}

/** Cell S's arms; a frame's bytes in each, from the series' file and its metadata: docs/phone-rows/round-2.md §Cell S */
export const STORE_ARMS = ["none", "coded", "decoded"];
export const frameBytes = (meta, seriesBytes) => ({
  coded: Math.round(seriesBytes / meta.frameCount),
  decoded: meta.width * meta.height * (meta.channels ?? 1) * (meta.bitsStored > 8 ? 2 : 1),
});

/** Cell S: `rounds` rounds of the three arms in Williams order, each load a fill of the page view writing its arm's frames. */
export function storeCell(series, rounds, bytes) {
  return Array.from({ length: rounds }, (_, r) => order(STORE_ARMS, r).map((arm) => (
    { cell: "S", arm, view: "page", series, round: r, counted: true, store: arm, storeBytes: bytes[arm] ?? 0 }
  ))).flat();
}

/** Cell 3's loads as cell D, the same protocol on the serving laptop's own Chrome. */
const asDesktop = (loads) => loads.filter((l) => l.cell === "3").map((l) => ({ ...l, cell: "D" }));

/**
 * The loads `cells` names (all without it), cells W and M on `view`. Cells 3, D and W hold the whole series and their
 * worker loads carry the start's fix; every load of a named cell runs `round-view.js` on the view's thread.
 */
export function shapeLoads(loads, cells, metaOf, view, dragPairs = 0, storeRounds = 0, seriesBytes = 0) {
  const memory = cells?.includes("M") ? memoryCell(view, metaOf(view)).map((l) => ({ ...l, url: pageOf(l) })) : [];
  const drag = cells?.includes("W") ? dragCell(view, dragPairs).map((l) => ({ ...l, url: pageOf(l) })) : [];
  const store = cells?.includes("S") ? storeCell(view, storeRounds, frameBytes(metaOf(view), seriesBytes)).map((l) => ({ ...l, url: pageOf(l) })) : [];
  const desktop = cells?.includes("D") ? asDesktop(loads) : [];
  const whole = (l) => ["3", "D", "W", "S"].includes(l.cell);
  const shaped = [...loads.filter((l) => !cells || cells.includes(l.cell)), ...desktop, ...drag, ...memory, ...store]
    .map((l) => (whole(l) ? { ...l, budget: metaOf(view).frameCount } : l))
    .map((l) => ({ ...l, url: `${l.url}${l.budget ? `&budget=${l.budget}` : ""}${whole(l) && l.view === "worker" ? `&opts=${START_FIX}` : ""}${l.store ? `&store=${l.store}&storeBytes=${l.storeBytes}` : ""}${cells ? "&thread=1" : ""}` }));
  if (!shaped.length) throw new Error(`--cells ${cells} names no cell of the round`);
  return shaped;
}

export async function roundPlan({ dir, run, dial, views = SERIES, quick = false, counts = {}, cells, commit }) {
  if (!dial || dial.startsWith("-")) throw new Error(`--dial needs the laptop's address the phone dials, got ${JSON.stringify(dial)}`);
  const exactOf = (v) => JSON.parse(readFileSync(`${dir}/${v}.metadata.json`)).exactSeries;
  const pairs = views.map((v) => ({ view: v, exact: exactOf(v) }));
  const hash = JSON.parse(readFileSync(`${ROOT}/client/dev-transport.json`)).cert_sha256;
  const transport = (port) => {
    const file = `${run}/t-${port}.json`;
    writeFileSync(file, JSON.stringify({ wt_url: `https://${dial}:${port}/`, cert_sha256: hash }));
    return file;
  };
  const cert = ["--cert-pem", `${ROOT}server/dev-cert/cert.pem`, "--key-pem", `${ROOT}server/dev-cert/key.pem`];
  const quic = (port, id) => ({ cmd: [`${ROOT}target/release/series-server`, "--port", String(port), "--congestion", "cubic-restart", "--series", `${dir}/${id}.sbnd`, ...cert], readyLine: "transport=" });
  const beacon = `${run}/beacon.jsonl`;
  const host = (port, meta, quicPort, exact) => ({
    cmd: ["python3", `${ROOT}server/dev-server.py`, "--bind", "127.0.0.1", "--port", String(port), "--beacon", beacon, "--revalidate", "--served", `${run}/served.jsonl`,
      "--metadata", `${dir}/${meta}.metadata.json`, "--transport", transport(quicPort),
      ...(exact ? ["--exact-metadata", `${dir}/${exact.id}.metadata.json`, "--exact-transport", transport(exact.port)] : [])],
    ready: `http://127.0.0.1:${port}/`,
  });
  const servers = pairs.flatMap(({ view, exact }, s) => [
    quic(QUIC[s][0], view), quic(QUIC[s][1], exact),
    host(PAGE[s][0], view, QUIC[s][0], { id: exact, port: QUIC[s][1] }), host(PAGE[s][1], exact, QUIC[s][1]),
  ]);
  const sized = cells ? { ...ROUND2, ...counts } : counts;
  const loads = shapeLoads(await roundLoads({ quick, counts: sized }), cells, (v) => JSON.parse(readFileSync(`${dir}/${v}.metadata.json`)), views[0], sized.dragPairs, sized.storeRounds, statSync(`${dir}/${views[0]}.sbnd`).size);
  return { commit, gapS: quick ? QUICK.gapS : 15, fillS: 120, budgetsS: { ...BUDGETS, M: 900 }, blocks: [{ name: "wifi", servers, loads }] };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [dir, run, ...rest] = process.argv.slice(2);
  if (!dir || !run) throw new Error("usage: node lab/devices/round_plan.mjs DIR RUN --dial ADDR [--views V1,V2] [--quick] [--rounds N] [--pairs N] [--bench-reps N]");
  const opt = (k) => (rest.includes(k) ? rest[rest.indexOf(k) + 1] : undefined);
  mkdirSync(run, { recursive: true });
  const commit = execFileSync("git", ["-C", ROOT, "rev-parse", "HEAD"]).toString().trim();
  const plan = await roundPlan({ dir: resolve(dir), run: resolve(run), dial: opt("--dial"), views: opt("--views")?.split(","), quick: rest.includes("--quick"), counts: countsOf(rest), cells: opt("--cells")?.split(","), commit });
  writeFileSync(`${run}/plan.json`, JSON.stringify(plan, null, 1));
  console.log(`${run}/plan.json: ${plan.blocks[0].loads.length} loads at ${commit}; adb reverse ${PAGE_PORTS.join(", ")} and the round's port`);
}
