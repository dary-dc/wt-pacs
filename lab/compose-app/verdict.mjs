// Each visit's passes (docs/native/evidence/compose-app.md §The visit), one JSON row per visit on stdout.
//   node lab/compose-app/verdict.mjs OUT SYSTEM     OUT holds visit.json and <round>-<kind>/ as android/run.sh and ios/run.sh leave them
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { paintReference } from "../../client/paint/reference.js";
import { hasher } from "../../client/decode/xxh3.js";

const [out, system] = process.argv.slice(2);
const meta = JSON.parse(fs.readFileSync(path.join(out, "visit.json"))).metadata;
globalThis.fetch = async (file) => new Response(fs.readFileSync(file));
const xxh3 = await hasher();

/** An 8-bit RGBA or RGB PNG, as screencap and simctl write it, to RGBA rows. */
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
      const pred = [0, a, u, (a + u) >> 1, Math.abs(p - a) <= Math.abs(p - u) && Math.abs(p - a) <= Math.abs(p - c) ? a : Math.abs(p - u) <= Math.abs(p - c) ? u : c][f];
      rows[y * stride + x] = (v + pred) & 255;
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

/** The kept samples against the series' digest, then the painted RGBA against client/paint/reference.js on them. */
function painted(dir, name, rows, i) {
  const rgbaFile = path.join(dir, `${name}.rgba`);
  const samplesFile = path.join(dir, `${name}.samples`);
  if (!fs.existsSync(rgbaFile) || !fs.existsSync(samplesFile)) return { error: "not kept" };
  const display = rows.paints.find((p) => p.i === i && p.display)?.display;
  if (!display) return { error: "no display kept" };
  const bytes = fs.readFileSync(samplesFile);
  if (xxh3.init().update(bytes).digest() !== meta.digests.frames[i]) return { error: "samples differ from the frame's digest" };
  const View = (meta.channels ?? 1) === 3 || meta.bitsStored <= 8 ? Uint8Array : meta.signed ? Int16Array : Uint16Array;
  const samples = new View(bytes.buffer, bytes.byteOffset, bytes.byteLength / View.BYTES_PER_ELEMENT);
  const frame = { width: meta.width, height: meta.height, bits: meta.bitsStored, components: meta.channels ?? 1, signed: !!meta.signed, samples };
  const ref = paintReference(frame, display, rows.side, rows.side, 1);
  return differ(fs.readFileSync(rgbaFile), ref);
}

/** The screenshot's frame-view rectangle against the RGBA painted last. */
function screen(dir, rows) {
  const file = path.join(dir, "screen.png");
  const last = path.join(dir, "scroll.rgba");
  if (!fs.existsSync(file) || !fs.existsSync(last) || !rows.view) return { error: "no screenshot, last paint or view rectangle" };
  const shot = png(file);
  const { x, y } = rows.view;
  const side = rows.side;
  const crop = Buffer.alloc(side * side * 4);
  for (let r = 0; r < side; r++) shot.rgba.copy(crop, r * side * 4, ((y + r) * shot.width + x) * 4, ((y + r) * shot.width + x + side) * 4);
  const painted = fs.readFileSync(last);
  let band = [Infinity, -1];
  for (let k = 0; k < crop.length; k++) if (crop[k] !== painted[k]) band = [Math.min(band[0], Math.floor(k / 4 / side)), Math.max(band[1], Math.floor(k / 4 / side))];
  return { ...differ(crop, painted), shot: `${shot.width}x${shot.height}`, at: [x, y], rowsDiffering: band[1] < 0 ? null : band };
}

let failed = 0;
for (const name of fs.readdirSync(out).filter((d) => /^\d+-(plain|change)$/.test(d)).sort()) {
  const dir = path.join(out, name);
  const kind = name.split("-")[1];
  const file = path.join(dir, `${kind}.json`);
  if (!fs.existsSync(file)) {
    console.log(JSON.stringify({ system, visit: name, error: "no rows" }));
    failed++;
    continue;
  }
  const rows = JSON.parse(fs.readFileSync(file));
  const n = rows.n;
  const mid = Math.floor(n / 2);
  const step = (s) => rows.steps.find((x) => x.name === s);
  const fill = step("fill");
  const checks = {
    first: rows.shown.some((s) => s.i === 0 && s.exact === true) && painted(dir, "first", rows, 0),
    fill: !!fill && fill.seen.exact === n && fill.seen.inexact === 0,
    jump: step("jump")?.i === mid && step("jump").lastShown?.exact === true && painted(dir, "jump", rows, mid),
    scroll: step("scroll")?.i === (mid + 10) % n && step("scroll").lastShown?.exact === true && painted(dir, "scroll", rows, (mid + 10) % n),
    screen: screen(dir, rows),
  };
  const equal = (c) => c && !c.error && c.worst === 0;
  const pass = equal(checks.first) && checks.fill && equal(checks.jump) && equal(checks.scroll);
  const dials = rows.native.filter((e) => e.dial !== undefined);
  const networks = rows.native.filter((e) => e.network);
  const row = { system, visit: name, pass, checks, missing: rows.missing, errors: rows.errors, fillMs: fill?.fillMs, dials, networks,
    ended: rows.native.filter((e) => e.ended !== undefined), renderer: rows.paints[0]?.renderer, paintThread: rows.paints[0]?.thread,
    collectThread: rows.native.find((e) => e.collectThread)?.collectThread };
  if (kind === "change") row.changeFill = { go: step("go")?.at, fillAt: fill?.at, networksAt: networks.map((e) => e.at) };
  failed += pass ? 0 : 1;
  console.log(JSON.stringify(row));
}
process.exit(failed ? 1 : 0);
