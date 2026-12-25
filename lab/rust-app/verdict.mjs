// Each visit's checks (docs/native/evidence/rust-app.md §The checks), one JSON row per visit on stdout; exit 1 when
// the plain visit fails or a check of the checks is not caught.
//   node lab/rust-app/verdict.mjs OUT SYSTEM     OUT holds visit.json and <visit>/<step>/ as android/run.sh and ios/run.sh leave them
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { paintReference } from "../../client/paint/reference.js";
import { hasher } from "../../client/decode/xxh3.js";

const [out, system] = process.argv.slice(2);
const meta = JSON.parse(fs.readFileSync(path.join(out, "visit.json"))).metadata;
globalThis.fetch = async (file) => new Response(fs.readFileSync(file));
const xxh3 = await hasher();

/** An 8-bit RGB or RGBA PNG, as screencap and simctl write it, to RGBA rows. */
function png(file) {
  const b = fs.readFileSync(file);
  let at = 8;
  let width, height, type;
  const idat = [];
  while (at < b.length) {
    const len = b.readUInt32BE(at);
    const kind = b.toString("latin1", at + 4, at + 8);
    const data = b.subarray(at + 8, at + 8 + len);
    if (kind === "IHDR") [width, height, type] = [data.readUInt32BE(0), data.readUInt32BE(4), data[9]];
    if (kind === "IDAT") idat.push(data);
    at += 12 + len;
  }
  const bpp = type === 6 ? 4 : 3;
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const stride = width * bpp;
  const rows = Buffer.alloc(height * stride);
  for (let y = 0; y < height; y++) {
    const f = raw[y * (stride + 1)];
    for (let x = 0; x < stride; x++) {
      const v = raw[y * (stride + 1) + 1 + x];
      const a = x >= bpp ? rows[y * stride + x - bpp] : 0;
      const u = y ? rows[(y - 1) * stride + x] : 0;
      const c = x >= bpp && y ? rows[(y - 1) * stride + x - bpp] : 0;
      const p = a + u - c;
      const paeth = Math.abs(p - a) <= Math.abs(p - u) && Math.abs(p - a) <= Math.abs(p - c) ? a : Math.abs(p - u) <= Math.abs(p - c) ? u : c;
      rows[y * stride + x] = (v + [0, a, u, (a + u) >> 1, paeth][f]) & 255;
    }
  }
  const rgba = Buffer.alloc(width * height * 4);
  for (let k = 0; k < width * height; k++) {
    for (let c = 0; c < 3; c++) rgba[4 * k + c] = rows[bpp * k + c];
    rgba[4 * k + 3] = bpp === 4 ? rows[bpp * k + 3] : 255;
  }
  return { width, height, rgba };
}

function differ(a, b) {
  if (a.length !== b.length) return { error: `${a.length} bytes, not ${b.length}` };
  let worst = 0;
  let count = 0;
  for (let k = 0; k < a.length; k++) {
    const d = Math.abs(a[k] - b[k]);
    if (d) count++;
    worst = Math.max(worst, d);
  }
  return { worst, count };
}

const equal = (c) => !!c && !c.error && c.worst === 0;

// Where the drag lets go, as a fraction of the slider: android/run.sh's swipe ends at its middle, src/lib.rs own_drag at 0.6.
const release = { "the system's touch": 0.5, "the app's own events": 0.6 };
const slackFrames = 3;

/** A step's last paint: its samples against the series' digest, its RGBA against client/paint/reference.js. */
function painted(dir) {
  const file = (f) => path.join(dir, f);
  if (!fs.existsSync(file("rows.json"))) return { error: "no rows" };
  const { rows, layout } = JSON.parse(fs.readFileSync(file("rows.json")));
  const paint = rows.filter((r) => r.paint !== undefined).at(-1);
  if (!paint || !fs.existsSync(file("last.rgba")) || !fs.existsSync(file("last.samples"))) return { error: "no paint kept", rows, layout };
  const bytes = fs.readFileSync(file("last.samples"));
  const result = { i: paint.paint, side: paint.side, rows, layout, paint };
  if (xxh3.init().update(bytes).digest() !== meta.digests.frames[paint.paint]) return { ...result, error: "samples differ from the frame's digest" };
  const View = (meta.channels ?? 1) === 3 || meta.bitsStored <= 8 ? Uint8Array : meta.signed ? Int16Array : Uint16Array;
  const samples = new View(bytes.buffer, bytes.byteOffset, bytes.byteLength / View.BYTES_PER_ELEMENT);
  const frame = { width: meta.width, height: meta.height, bits: meta.bitsStored, components: meta.channels ?? 1, signed: !!meta.signed, samples };
  const ref = paintReference(frame, paint.display, paint.side, paint.side, 1);
  return { ...result, ...differ(fs.readFileSync(file("last.rgba")), ref) };
}

/** The screenshot's frame square, at the top the app placed it, against the last paint. */
function screen(dir, p) {
  const file = path.join(dir, "screen.png");
  if (!fs.existsSync(file) || p.error) return { error: "no screenshot or no paint" };
  const shot = png(file);
  const { side, layout } = p.paint;
  const top = layout.top;
  if (side > shot.width || top + side > shot.height) return { error: `a ${side} square at ${top} is outside the ${shot.width}x${shot.height} shot` };
  const crop = Buffer.alloc(side * side * 4);
  for (let r = 0; r < side; r++) shot.rgba.copy(crop, r * side * 4, ((top + r) * shot.width) * 4, ((top + r) * shot.width + side) * 4);
  const last = fs.readFileSync(path.join(dir, "last.rgba"));
  let band = [Infinity, -1];
  for (let k = 0; k < crop.length; k++) if (crop[k] !== last[k]) band = [Math.min(band[0], Math.floor(k / 4 / side)), Math.max(band[1], Math.floor(k / 4 / side))];
  return { ...differ(crop, last), shot: `${shot.width}x${shot.height}`, top, rowsDiffering: band[1] < 0 ? null : band };
}

const short = (p) => ({ i: p.i, side: p.side, worst: p.worst, count: p.count, error: p.error });
let failed = 0;
for (const visit of fs.readdirSync(out).filter((d) => ["plain", "alter", "deaf"].includes(d)).sort()) {
  const dir = (step) => path.join(out, visit, step);
  const step = (name) => (fs.existsSync(dir(name)) ? painted(dir(name)) : null);
  const [first, fill, drag, back, turned, network] = ["first", "fill", "drag", "return", "rotate", "network"].map(step);
  const n = meta.frameCount;
  const tap = step("tap");
  const before = tap ?? drag;
  const frames = (fill?.rows ?? []).filter((r) => r.frame !== undefined);
  const checks = {
    first: first && first.i === 0 && equal(first) ? true : first && short(first),
    fill: frames.length >= n && frames.every((r) => r.exact === true) ? true : { frames: frames.length, inexact: frames.filter((r) => r.exact !== true).length },
    drag: null,
    touch: drag ? (drag.rows.some((r) => r.ownDrag) ? "the app's own events" : "the system's touch") : null,
    return: back && back.i === before?.i && equal(back) && equal(screen(dir("return"), back)) ? true : back && { ...short(back), screen: screen(dir("return"), back) },
  };
  if (drag) {
    const at = Math.round(release[checks.touch] * (n - 1));
    checks.drag = Math.abs(drag.i - at) <= slackFrames && drag.rows.some((r) => r.moved !== undefined) && equal(drag) ? true : { ...short(drag), at };
  }
  if (tap) checks.tap = { i: tap.i, exact: equal(tap), of: n };
  if (turned) {
    const wide = turned.layout && turned.layout.width > turned.layout.height;
    checks.rotate = wide && turned.i === before?.i && turned.side !== before?.side && equal(turned) && equal(screen(dir("rotate"), turned))
      ? true : { wide, ...short(turned), screen: screen(dir("rotate"), turned) };
  }
  if (network) {
    const words = network.rows.filter((r) => r.word && r.changed);
    const passedAt = words.find((r) => r.passed)?.at;
    const redial = network.rows.find((r) => r.cause === "network" && r.ok && passedAt !== undefined && r.at >= passedAt);
    checks.network = words.length && redial ? true : { words, dials: network.rows.filter((r) => r.dial !== undefined) };
  }
  const screens = Object.fromEntries(["first", "drag"].map((s) => [s, fs.existsSync(dir(s)) ? screen(dir(s), painted(dir(s))) : null]));
  const pass = Object.entries(checks).every(([k, v]) => ["touch", "tap"].includes(k) || v === true);
  const caught = { plain: pass, alter: checks.first !== true, deaf: checks.network !== undefined && checks.network !== true && checks.network.words?.length > 0 }[visit];
  failed += caught ? 0 : 1;
  const renderer = first?.rows?.find((r) => r.renderer)?.renderer;
  const errors = (network ?? back ?? first)?.rows?.filter((r) => r.error) ?? [];
  console.log(JSON.stringify({ system, visit, pass, caught, checks, screens, renderer, errors }));
}
// Reported, not a check: docs/native/README.md holds the fitted paint to this many codes off the reference.
const fitBound = 1;
for (const step of ["first", "rotate"].filter((s) => fs.existsSync(path.join(out, "fit", s)))) {
  const p = painted(path.join(out, "fit", step));
  const shown = screen(path.join(out, "fit", step), p);
  console.log(JSON.stringify({ system, visit: "fit", step, ...short(p), bound: fitBound, within: !p.error && p.worst <= fitBound, screen: shown }));
}
// The drag's arms (android/run.sh drags) start and end on the slider of the upright layout the drags leave.
for (const visit of fs.readdirSync(out).filter((d) => fs.existsSync(path.join(out, d, "drags", "arms.jsonl"))).sort()) {
  const { x0, x1 } = JSON.parse(fs.readFileSync(path.join(out, visit, "drags", "rows.json"))).layout.slider;
  const arms = fs.readFileSync(path.join(out, visit, "drags", "arms.jsonl"), "utf8").trim().split("\n").map((l) => JSON.parse(l));
  const off = arms.filter((a) => a.x.some((x) => x < x0 || x > x1)).map((a) => a.x);
  failed += off.length ? 1 : 0;
  console.log(JSON.stringify({ system, visit, step: "arms", slider: [x0, x1], arms: arms.length, onSlider: !off.length, off }));
}
process.exit(failed ? 1 : 0);
