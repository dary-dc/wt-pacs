// The one want message written three ways, and the messages a gesture sends under today's and under each list's
// send rule: counted over the product's own `wantOrder`. docs/design/protocol-metrics.md §7
//
//   node lab/want-message/forms.mjs            # the tables, as markdown
//   node lab/want-message/forms.mjs --check    # the trial's RETURN path: the list as built sends 27
import { decodedCount, wantOrder } from "../../client/view/controller.js";

const CAP = 1024;
const bytesUp = (order) => JSON.stringify({ op: "want", order }).length;

/** Ranges in the list's own order: a run of neighbours in one direction is one entry, a lone frame an index. */
export function asRanges(frames) {
  const out = [];
  for (const i of frames) {
    const r = out.at(-1);
    const d = r && (Array.isArray(r) ? Math.sign(r[1] - r[0]) : 0);
    const end = r === undefined ? null : Array.isArray(r) ? r[1] : r;
    if (r !== undefined && Math.abs(i - end) === 1 && (d === 0 || d === i - end)) out[out.length - 1] = [Array.isArray(r) ? r[0] : r, i];
    else out.push(i);
  }
  return out;
}

/** The three forms of one want: every frame an index; ranges in the exact order; the window exact, the rest as at most two ranges. */
export function forms(order, window) {
  const head = order.slice(0, window);
  const rest = order.slice(window);
  const top = Math.max(...head), bottom = Math.min(...head);
  const ahead = rest.filter((i) => i > top), behind = rest.filter((i) => i < bottom);
  // Contiguous past the window, so each side is one range; anything else would be cut and is counted as such.
  const outside = rest.length - ahead.length - behind.length;
  const tail = [];
  if (ahead.length) tail.push(ahead.length > 1 ? [Math.min(...ahead), Math.max(...ahead)] : ahead[0]);
  if (behind.length) tail.push(behind.length > 1 ? [Math.max(...behind), Math.min(...behind)] : behind[0]);
  return { indexes: order, ranges: asRanges(order), window: [...asRanges(head), ...tail], outside };
}

/** Frames the reader steps through, and the decoded window's frames after each step, as the controller computes them. */
function walk(n, g, w, from, path) {
  let c = from, toward = 0, last = 0, turned = true, held = new Set();
  const windows = [];
  for (const to of path) {
    const step = to - c, sign = Math.sign(step);
    if (sign) {
      const against = sign !== last;
      turned = against && Math.abs(step) === 1;
      if (!against) toward = sign;
      last = sign;
    }
    c = to;
    const order = wantOrder(c, n, g, toward, turned ? held : new Set());
    const decoded = order.slice(0, decodedCount(order, w, g));
    held = new Set(decoded.map((i) => Math.floor(i / g)));
    windows.push(decoded);
  }
  return windows;
}

/**
 * Messages up for `s` steps forward from rest inside one round trip (nothing lands meanwhile), each step its own
 * animation frame, then until every frame they added is named. Today's (`serveWant`, its cache and its ended
 * frames left out): an ask a frame, four owed at most; a run of four or more ascending at the head when no ask is owed,
 * waited on while its next frame is the head, else ended. A list sent on every change; a list sent when its head
 * (the first `k` frames not landed) changes, or when what it names and has not landed is under `k` frames.
 */
function gesture(n, g, w, s, k) {
  const c0 = Math.floor(n / 2);
  const path = [c0 - 2, c0 - 1, c0, ...Array.from({ length: s }, (_, j) => c0 + 1 + j)];
  const windows = walk(n, g, w, c0 - 3, path);
  const landed = new Set(windows[2]);
  const after = windows.slice(3);
  // Today's: frames land asks first, in the order asked, then the run's; each landing serves the want again.
  let today = 0;
  const got = new Set(landed), asks = [], run = [], asked = new Set(landed);
  const serve = (win) => {
    const wire = win.filter((i) => !got.has(i));
    if (!wire.length || (run.length && wire[0] === Math.min(...run))) return;
    // An ask ends the run: what it had not delivered is asked again.
    run.splice(0).forEach((i) => asked.delete(i));
    const unsent = wire.filter((i) => !asked.has(i));
    let ascending = 1;
    while (ascending < unsent.length && unsent[ascending] === unsent[ascending - 1] + 1) ascending++;
    if (!asks.length && unsent[0] === wire[0] && ascending >= 4) {
      today += 1;
      unsent.slice(0, ascending).forEach((i) => (asked.add(i), run.push(i)));
      return;
    }
    for (const i of unsent.slice(0, Math.max(0, 4 - asks.length))) (asked.add(i), asks.push(i), (today += 1));
  };
  for (const win of after) serve(win);
  const last = after.at(-1);
  for (let next; (next = asks.shift() ?? run.shift()) !== undefined; ) (got.add(next), serve(last));
  // The lists.
  const named = (win) => win.filter((i) => !landed.has(i));
  let everyChange = 0, prev = JSON.stringify(named(windows[2]));
  for (const win of after) {
    const now = JSON.stringify(named(win));
    if (now !== prev) everyChange += 1;
    prev = now;
  }
  let onHead = 0, sent = named(windows[2]);
  for (const win of after) {
    const want = named(win);
    if (JSON.stringify(want.slice(0, k)) !== JSON.stringify(sent.slice(0, k))) (onHead += 1, (sent = want));
  }
  // Frames land in the sent list's order; the page sends again once fewer than k of it are still to land and more is wanted.
  const final = named(last);
  for (;;) {
    const left = sent.filter((i) => !landed.has(i));
    const more = final.some((i) => !sent.includes(i) && !landed.has(i));
    if (left.length < k && more) {
      onHead += 1;
      sent = final.filter((i) => !landed.has(i));
      continue;
    }
    if (!left.length) break;
    landed.add(left[0]);
  }
  const before = new Set(windows[2]);
  return { today, everyChange, onHead, added: new Set(after.flat().filter((i) => !before.has(i))).size };
}

/** The trial's RETURN path (series of 50, window of 15, groups of 1): lists the list as built sends, one a change but by landing. */
function check() {
  const path = [...Array.from({ length: 30 }, (_, j) => j + 1), 3];
  const windows = walk(50, 1, 15, 0, path);
  const have = new Set(wantOrder(0, 50, 1).slice(0, 15));
  let sent = 0, prev = "[]";
  for (const win of windows) {
    const wire = JSON.stringify(win.filter((i) => !have.has(i)));
    if (wire !== prev) sent += 1;
    prev = wire;
    win.forEach((i) => have.add(i));
  }
  return sent;
}

if (process.argv.includes("--check")) {
  console.log(`RETURN, the list on every change: ${check()} messages (measured: 27)`);
  process.exit(0);
}

const row = (cells) => `| ${cells.join(" | ")} |`;
console.log("### Entries and bytes up of one whole-series want, the reader at the middle\n");
console.log(row(["N", "group", "reader", "window", "indexes: entries, B", "ranges: entries, B", "window exact + two ranges: entries, B"]));
console.log(row(Array(7).fill("---")));
for (const n of [50, 300, 1000, 2000])
  for (const g of [1, 8])
    for (const toward of [0, 1])
      for (const w of [15, 64, 512].filter((x) => x < n)) {
        const order = wantOrder(Math.floor(n / 2), n, g, toward);
        const f = forms(order, decodedCount(order, w, g));
        if (f.outside) throw new Error(`n ${n} g ${g} w ${w}: ${f.outside} frames past the window not on either side`);
        const cell = (o) => `${o.length}${o.length > CAP ? " (over the cap)" : ""}, ${bytesUp(o)}`;
        console.log(row([n, g, toward ? "moving" : "still", w, cell(f.indexes), cell(f.ranges), cell(f.window)]));
      }

console.log("\n### Messages up for s steps forward inside one round trip, from rest, a series of 300\n");
console.log(row(["group", "window", "k", "s", "frames added", "today (asks, runs)", "a list on every change", "a list on its head or refill"]));
console.log(row(Array(8).fill("---")));
for (const g of [1, 8])
  for (const w of [15, 64])
    for (const k of [2, 10])
      for (const s of [1, 2, 5, 10, 20]) {
        const r = gesture(300, g, w, s, k);
        console.log(row([g, w, k, s, r.added, r.today, r.everyChange, r.onHead]));
      }
