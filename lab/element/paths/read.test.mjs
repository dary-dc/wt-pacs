// node lab/element/paths/read.test.mjs — protocol C's reader: one definition of on time for both paths, with the protocol
// review's M1 (the element's missing frames bound the share both ways), M2 (two paints before one step: the earlier not
// shown) and M3 (the anchor a median, so one frame's error does not move the loop).
import { caught, decoderOf, elementPresented, moves, onTime, oursPresented, periodOf, playback } from "./read.mjs";

let failed = 0;
const check = (ok, what) => ok || (failed++, console.error(`FAIL ${what}`));
const P = 1000 / 60;
const fps = 32;
const n = 8;
const grid = Array.from({ length: 400 }, (_, k) => 1000 + k * P);

/** The period is the median rendering interval: one long frame does not move it. */
check(Math.abs(periodOf([0, P, 2 * P, 3 * P + 40, 4 * P + 40]) - P) < 1e-9, "P: the median interval");

/** Our paints each one period apart, ending well before a step: every frame after the first on time. */
{
  const log = Array.from({ length: n }, (_, i) => ({ i, end: 1000 + (1000 * i) / fps + 2 }));
  const shown = oursPresented(log, grid, n);
  const r = onTime(shown, n, fps, P);
  check(r.low === 1 && r.high === 1 && r.missing === 0, "our path, on its clock: all on time");
}

/** M2: two paints before one rendering step: the earlier is counted not shown, so missing and late. */
{
  const log = Array.from({ length: n }, (_, i) => ({ i, end: 1000 + (1000 * i) / fps + 2 }));
  log[4].end = log[5].end - 1;
  const at = (t) => grid.find((r) => r >= t);
  log[4].end = at(log[5].end) - P + 0.5;
  log[5].end = at(log[4].end) - 0.1;
  const shown = oursPresented(log, grid, n);
  check(!shown.some((e) => e.i === 4) && shown.some((e) => e.i === 5), "M2: of two paints before one step, the earlier is not shown");
  check(onTime(shown, n, fps, P).missing === 1, "M2: it is counted missing");
}

/** The unwrapped index of the cine's log splits into loops at each wrap. */
{
  const log = Array.from({ length: 3 * n }, (_, i) => ({ i, end: 1000 + (1000 * i) / fps + 2 }));
  const row = { arm: "O-sw8", play: { log, raf: grid, rafBefore: grid.slice(0, 61), n, fps } };
  const p = playback(row, 3);
  check(p.loops.length === 3 && p.loops.every((l) => l.low === 1), "three loops read from an unwrapped log, each on time");
  check(playback(row, 2).loops.length === 2, "loops past the asked count are dropped");
}

/** A frame presented later than its due plus P is late; one earlier frame's error does not move the anchor (M3). */
{
  const loop = Array.from({ length: n }, (_, i) => ({ i, at: 1000 + (1000 * i) / fps }));
  loop[0].at -= 50;
  loop[1].at -= 50;
  loop[6].at += P + 5;
  const r = onTime(loop, n, fps, P);
  check(Math.abs(r.t0 - 1000) < 1e-9, "M3: the anchor is the median over the loop, not frame 0's");
  check(r.low === 6 / 7, "frame 6, a period and 5 ms past due, is late; the rest on time");
}

/** M1: the element's frames it never called back are a bound: late in `low`, on time in `high`. */
{
  const log = Array.from({ length: n }, (_, i) => ({ i, expected: (1000 * i) / fps, paused: false })).filter((e) => e.i !== 3);
  const shown = elementPresented(log, 1000);
  const r = onTime(shown, n, fps, P, true);
  check(r.missing === 1 && r.low === 6 / 7 && r.high === 1, "M1: an unreported frame bounds the share both ways");
  check(onTime(shown, n, fps, P, false).high === 6 / 7, "our path's missing frames are not shown: no upper bound");
  check(elementPresented([...log, { i: 2, expected: 999, paused: true }], 1000).length === log.length, "a paused callback is no presentation");
}

/** Moves: by kind, a move never seen counted apart, the share over 1.3 P. */
{
  const row = { moves: [{ kind: "start", i: 0, ms: 5 }, { kind: "forward", i: 1, ms: 10 }, { kind: "forward", i: 2, ms: 20 }, { kind: "forward", i: 3, ms: 23 }, { kind: "back", i: 1, ms: null }] };
  const m = moves(row, P);
  check(m.forward.n === 3 && m.forward.over === 1 / 3 && m.back.unseen === 1 && m.back.n === 0, "moves: n, the share over 1.3 P, the unseen");
}

/** The planted slow paint: a row whose loops 2-3 lose a quarter of their frames is caught against clean rows; one that does not is missed. */
{
  const rowOf = (lateEvery) => {
    const log = Array.from({ length: 3 * n }, (_, i) => ({ i, end: 1000 + (1000 * i) / fps + 2 + (lateEvery && i % lateEvery === lateEvery - 1 ? 40 : 0) }));
    return { arm: "O-sw8", set: "ramp", round: 0, run: 0, play: { log, raf: grid, rafBefore: grid.slice(0, 61), n, fps } };
  };
  check(caught([rowOf(4)], "slow", [rowOf(0)]).all, "slow: a late fourth frame is caught");
  check(!caught([rowOf(0)], "slow", [rowOf(0)]).all, "slow: a clean row is not caught");
  check(!caught([rowOf(4)], "slow", []).all, "slow: no clean rows, nothing caught");
  const elementOf = (lateEvery) => ({ arm: "E", set: "ramp", round: 0, run: 0, play: { timeOrigin: 1000, rafBefore: grid.slice(0, 61), n, fps,
    log: Array.from({ length: 3 * n }, (_, k) => ({ i: k % n, expected: (1000 * k) / fps + (lateEvery && k % lateEvery === lateEvery - 1 ? 40 : 0), paused: false })) } });
  check(!caught([elementOf(4)], "slow", [elementOf(0)]).all, "slow: the element's rows cannot carry it, late or not");
  check(!caught([{ ...elementOf(4), arm: "D" }], "slow", [{ ...elementOf(0), arm: "D" }]).all, "slow: nor can the seek arm's");
}

/** A row whose page was ever hidden is void: never caught, and never a clean row's baseline. */
{
  const rowOf = (lateEvery, hidden = false) => {
    const log = Array.from({ length: 3 * n }, (_, i) => ({ i, end: 1000 + (1000 * i) / fps + 2 + (lateEvery && i % lateEvery === lateEvery - 1 ? 40 : 0) }));
    return { arm: "O-sw8", set: "ramp", round: 0, run: 0, hidden, play: { log, raf: grid, rafBefore: grid.slice(0, 61), n, fps } };
  };
  check(!caught([rowOf(4, true)], "slow", [rowOf(0)]).all, "hidden: a hidden planted row is not caught");
  check(caught([rowOf(4)], "slow", [rowOf(0), rowOf(4, true), rowOf(4, true)]).all, "hidden: hidden clean rows are left out of the baseline");
  const drop = { arm: "E", set: "ramp", round: 0, run: 0, hidden: true, play: { timeOrigin: 1000,
    log: Array.from({ length: 3 * 8 }, (_, k) => ({ i: k % 8, expected: (1000 * k) / fps, paused: false })).filter((e) => e.i !== 7) } };
  check(!caught([drop], "drop7").all, "hidden: a hidden drop7 row is not caught");
}

/** The planted frame 7: caught only when no loop of the element's presents it; an errored row is never caught. */
{
  const rowOf = (drop) => {
    const log = Array.from({ length: 3 * 8 }, (_, k) => ({ i: k % 8, expected: (1000 * k) / fps, paused: false })).filter((e) => !(drop && e.i === 7));
    return { arm: "E", set: "ramp", round: 0, run: 0, play: { log, timeOrigin: 1000 } };
  };
  check(caught([rowOf(true)], "drop7").all, "drop7: frame 7 absent from every loop is caught");
  check(!caught([rowOf(false)], "drop7").all, "drop7: a clean row is not caught");
  check(!caught([{ ...rowOf(true), arm: "O-sw8" }], "drop7").all, "drop7: only the element's rows can carry it");
  const once = rowOf(false);
  once.play.log = once.play.log.filter((e, k) => !(k < 8 && e.i === 7));
  check(!caught([once], "drop7").all, "drop7: frame 7 absent from one loop only is not caught");
  check(!caught([{ ...rowOf(true), play: { log: [], timeOrigin: 1000 } }], "drop7").all, "drop7: a row with no loop is not caught");
  check(!caught([{ ...rowOf(true), error: "x" }], "drop7").all && !caught([], "drop7").all, "drop7: an error or no row is not caught");
}

/** The decoder of a row: only the log lines inside its wall clock; any software name makes the row software. */
{
  const lines = ["1000.000 I c2.qti.av1.decoder start", "1002.500 I CCodec c2.qti.av1.decoder", "1009.000 I c2.android.av1.decoder"];
  check(decoderOf({ wallStart: 1001000, wallEnd: 1005000 }, lines).path === "hardware", "decoder: the hardware name inside the row");
  check(decoderOf({ wallStart: 1000000, wallEnd: 1010000 }, lines).path === "software", "decoder: a software name makes it software");
  check(decoderOf({ wallStart: 1003000, wallEnd: 1005000 }, lines).path === "none named", "decoder: none inside the row");
}

console.log(failed ? `paths reader: ${failed} claims fail` : "paths reader: every claim holds");
process.exit(failed ? 1 : 0);
