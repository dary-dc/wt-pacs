// The trial's checks (docs/app/evidence/valdi-trial.md §The visit), one JSON row each on stdout.
//   node lab/valdi-app/verdict.mjs OUT SYSTEM     OUT as android/visit.sh and ios/visit.sh leave it
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { paintReference } from "../../client/paint/reference.js";

const [out, system] = process.argv.slice(2);
const SIDE = 256;
// As core/src/series.rs.
const display = {
  photometric: "MONOCHROME2", invert: false, slope: 1, intercept: 0,
  voi: { center: 2048, width: 4096, function: "LINEAR" },
  view: { fit: false, zoom: 1, panX: 0, panY: 0, rotate: 0, flipH: false, flipV: false },
};
function frame(slice) {
  const samples = new Uint16Array(SIDE * SIDE);
  for (let k = 0; k < samples.length; k++) samples[k] = ((k % SIDE) * 16 + Math.floor(k / SIDE) + slice * 128) % 4096;
  return { width: SIDE, height: SIDE, bits: 12, components: 1, signed: false, samples };
}

/** An 8-bit RGBA or RGB PNG, as screencap and simctl write it, to RGBA rows: lab/rn-app/verdict.mjs's. */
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

const say = (check, result) => console.log(JSON.stringify({ system, check, ...result }));
const file = path.join(out, "trial", "rows.jsonl");
if (!fs.existsSync(file)) {
  say("rows", { error: "no rows" });
  process.exit(0);
}
const rows = fs.readFileSync(file, "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
const where = (event) => rows.filter((r) => r.event === event);
const painted = where("painted");

for (const r of painted.filter((r) => r.detail.kept)) {
  const rgba = fs.readFileSync(path.join(out, "trial", r.detail.kept.file));
  const ref = paintReference(frame(r.detail.slice), display, r.detail.width, r.detail.height, 1);
  say("read-back", { file: r.detail.kept.file, from: r.detail.kept.from, size: [r.detail.width, r.detail.height], ...differ(rgba, ref) });
}

const slices = painted.map((r) => r.detail.slice);
say("slider", { applied: where("slice applied").length, paintedSlices: [...new Set(slices)].length, last: slices.at(-1) });

const touches = where("touch");
say("painter touch", { rows: touches.length, on: [...new Set(touches.map((r) => r.detail.on))], pointers: Math.max(0, ...touches.map((r) => r.detail.pointers)) });

const views = [...new Set(where("view created").map((r) => r.detail.view))];
say("leave and return", {
  viewsCreated: views.length,
  outOfWindow: where("view out of window").length,
  detachedWithSurface: where("detached").filter((r) => r.detail.had_surface).length,
  attached: where("attached").length,
  attachFailed: where("attach failed").map((r) => r.detail),
  paintFailed: where("paint failed").length,
});
say("rotation", {
  asked: where("orientation asked").map((r) => r.detail.landscape),
  refused: where("orientation refused").map((r) => r.detail),
  sizes: [...new Set(rows.filter((r) => ["surface changed", "layout", "resized"].includes(r.event)).map((r) => `${r.detail.width}x${r.detail.height}`))],
});

const threads = {};
for (const r of rows) (threads[r.event] ??= new Set()).add(r.detail?.on ?? r.thread);
say("threads", Object.fromEntries(Object.entries(threads).map(([k, v]) => [k, [...v]])));
const renderer = where("attached")[0]?.detail;
say("renderer", { renderer: renderer?.renderer, format: renderer?.format });

// The screen after Add: the painter's rectangle against the paint kept for the slice shown, on the latest surface.
const shot = path.join(out, "4-added.png");
const surface = where("attached").length + where("attach failed").length;
const last = painted.findLast((r) => r.detail.kept?.file === `paint-${surface}-${slices.at(-1)}.rgba`);
const added = rows.findLastIndex((r) => r.event === "view created");
const placed = rows.slice(added).find((r) => r.detail?.screenX !== undefined);
if (fs.existsSync(shot) && last && placed) {
  const s = png(shot);
  const { width, height } = last.detail;
  const scale = width / (placed.detail.screenWidth ?? width);
  const [x, y] = [Math.round(placed.detail.screenX * scale), Math.round(placed.detail.screenY * scale)];
  const crop = Buffer.alloc(width * height * 4);
  for (let r = 0; r < height; r++) s.rgba.copy(crop, r * width * 4, ((y + r) * s.width + x) * 4, ((y + r) * s.width + x + width) * 4);
  say("screen", { shot: `${s.width}x${s.height}`, at: [x, y], against: last.detail.kept.file, ...differ(crop, fs.readFileSync(path.join(out, "trial", last.detail.kept.file))) });
} else say("screen", { error: "no screenshot, kept paint or placement" });
