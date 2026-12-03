/**
 * The predictions, written once from the calibration and never changed: §5's timing model per arm and R cell, with
 * each cell's own lines G_V and G_R (§11 Re-review, R1 to R3). docs/client/evidence/preview-vs-preview.md §5
 *
 *   node lab/resolution-preview/predict.mjs DIR CALIBRATION.jsonl > predictions.json
 */
import { readFileSync, readdirSync } from "node:fs";
import { memoryWindow } from "../../client/view/controller.js";

const [DIR, CALIBRATION] = process.argv.slice(2);

/** Each frame's coded bytes, from a .sbnd's index: "SBND", version, metadata length, frame count; then offset u64, length u32 a frame. */
export function frameBytes(file) {
  const b = readFileSync(file);
  if (b.toString("latin1", 0, 4) !== "SBND") throw new Error(`${file}: not a series bundle`);
  const n = b.readUInt32LE(12);
  return Array.from({ length: n }, (_, i) => b.readUInt32LE(16 + i * 12 + 8));
}

const sum = (v) => v.reduce((a, x) => a + x, 0);
const median = (v) => { const s = [...v].sort((a, b) => a - b); return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
/** The effective decode a frame on two decoders, ms: K2 (delivery-comparison.md §A3), measured; d_L = d_E / 4, theory. */
const DECODE = { dbts_b1: { V: 103.6, E: 23.1 }, dbts_c1: { V: 57.4 / 2, E: 15.4 / 2 } };
const RTT = { CLEAN: 2, LTE: 38, LOSS: 40 };
const GROUP = 8;
/** The initial window quinn starts with, bytes: §5's slow-start floor. */
const IW = 12_000;

/** Wire time for `bytes` at `G` bits a ms on a fresh session: the rate, or the slow start's rounds, whichever is longer. */
const wire1 = (bytes, G, rtt) => Math.max((8 * bytes) / G, rtt * Math.log2(1 + bytes / IW));
const wire = (bytes, G) => (8 * bytes) / G;

export function model({ C, G, Gv, rtt, d, b }) {
  const dL = d.E / 4;
  const first = { V: C + wire1(b.k, Gv, rtt) + 2 * d.V, R: C + rtt + wire1(b.level0, G, rtt) + 2 * dL, E: C + rtt + wire1(b.exact0, G, rtt) + 2 * d.E };
  const vFrames = Math.ceil(b.w / GROUP) * GROUP;
  const viewable = { V: C + Math.max(wire(b.view, Gv), vFrames * d.V), R: C + rtt + Math.max(wire(b.prefixes, G), b.w * dL), E: C + rtt + Math.max(wire(b.exact, G), b.w * d.E) };
  const exact = { R: C + rtt + Math.max(wire(b.exact, G), b.w * (dL + d.E)), E: C + rtt + Math.max(wire(b.exact, G), b.w * d.E) };
  // The lines: V turns decode-bound above G_V; R's prefixes beat V's decodes above G_R (bits a ms = kbit/s).
  const lines = { GV: (8 * b.view) / (vFrames * d.V), GR: (8 * b.prefixes) / (vFrames * d.V) };
  return { first, viewable, exact, lines };
}

function bytesOf(set) {
  const meta = JSON.parse(readFileSync(`${DIR}/${set}.metadata.json`));
  const w = Math.min(meta.frameCount, memoryWindow(meta));
  const exact = frameBytes(`${DIR}/${set}.sbnd`);
  const level = frameBytes(`${DIR}/${set}-level.sbnd`);
  const viewId = readdirSync(DIR).find((f) => f.startsWith(`${set}-q8-g8`) && f.endsWith(".sbnd"));
  const view = frameBytes(`${DIR}/${viewId}`);
  const n = meta.frameCount;
  const vFrames = Math.min(view.length, Math.ceil(w / GROUP) * GROUP);
  return {
    w, n, view: sum(view.slice(0, vFrames)), k: view[0], viewGroup0: sum(view.slice(0, GROUP)), exact: sum(exact.slice(0, w)), exact0: exact[0],
    prefixes: sum(level.slice(0, w)), level0: level[0], ell: sum(level.slice(0, n)) / sum(exact), v: sum(view) / sum(exact), b: sum(exact) / n,
    seriesBytes: { exact: sum(exact), view: sum(view), levelPrefixes: sum(level.slice(0, n)) },
  };
}

if (DIR && CALIBRATION) {
  const rows = readFileSync(CALIBRATION, "utf8").trim().split("\n").map((l) => JSON.parse(l)).filter((r) => r.calibration);
  const out = { written: new Date().toISOString(), cells: [] };
  for (const set of ["dbts_a1", "dbts_b1", "dbts_c1", "usb_cine"]) out[set] = bytesOf(set);
  const R_CELLS = [["dbts_b1", "phone"], ["dbts_b1", "desktop"], ["dbts_c1", "desktop"]];
  for (const link of ["CLEAN", "LTE", "LOSS"]) {
    for (const [set, screen] of R_CELLS) {
      const at = (arm) => rows.filter((r) => r.set === set && r.screen === screen && r.link === link && r.arm === arm && !r.errors.length && !r.capped);
      const [E, V] = [at("E"), at("V")];
      if (!E.length || !V.length) continue;
      const dial = (r) => r.first - r.pageFirstMs;
      const goodput = (r) => (8 * r.bytes) / (r.lastByte - dial(r));
      const C = median(V.map(dial));
      const G = median(E.map(goodput));
      const Gv = median(V.map(goodput));
      const b = out[set];
      const m = model({ C, G, Gv, rtt: RTT[link], d: DECODE[set], b });
      const side = G > m.lines.GR ? "R faster" : G < m.lines.GV ? "V faster" : "no side (between the lines)";
      const ratio = (o, a, z) => Math.round((o[a] / o[z]) * 1000) / 1000;
      out.cells.push({
        set, screen, link, calibrated: { C: Math.round(C), G_Mbit: +(G / 1000).toFixed(2), Gv_Mbit: +(Gv / 1000).toFixed(2) },
        lines_Mbit: { GV: +(m.lines.GV / 1000).toFixed(1), GR: +(m.lines.GR / 1000).toFixed(1) }, viewableSide: side,
        ms: Object.fromEntries(Object.entries(m).filter(([k]) => k !== "lines").map(([k, o]) => [k, Object.fromEntries(Object.entries(o).map(([a, t]) => [a, Math.round(t)]))])),
        predicted: { firstRV: ratio(m.first, "R", "V"), viewableRV: ratio(m.viewable, "R", "V"), exactRE: ratio(m.exact, "R", "E"), firstEV: ratio(m.first, "E", "V") },
      });
    }
  }
  console.log(JSON.stringify(out, null, 1));
}
