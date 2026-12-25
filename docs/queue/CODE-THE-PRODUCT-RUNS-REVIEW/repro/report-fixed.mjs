/**
 * The page's coverage, from browser-coverage.cjs's files of every visit, as one row a product file: its code lines, the
 * lines any visit ran, and every function no visit ran. A TypeScript file is counted in the bundle the page loads.
 *
 *   node lab/coverage/report.mjs OUT.json DIR...    DIR: a JS_COVERAGE_DIR; OUT.json the rows; a table to stdout
 */
import { execFileSync } from "node:child_process";
import { readFileSync, readdirSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const [OUT, ...DIRS] = process.argv.slice(2);
const BUNDLES = ["client/transport/ts/dist/session.js", "client/transport/ts/dist/ws-session.js", "client/telemetry/dist/session-telemetry.js"];
const PRODUCT = execFileSync("git", ["ls-files", "client"], { cwd: ROOT }).toString().split("\n")
  .filter((f) => /\.(js|mjs|ts)$/.test(f) && !/^client\/(native|contract)\/|\/test\/|\.test\.mjs$|check|\/built\/|\/dist\//.test(f));

const runs = new Map();
for (const dir of DIRS) for (const f of readdirSync(dir)) {
  for (const [key, s] of Object.entries(JSON.parse(readFileSync(path.join(dir, f))))) {
    const [url, served] = key.split("@");
    const r = runs.get(url) ?? { run: [], fns: new Map() };
    const file = path.join(ROOT, url);
    // A check that serves a file with a line put before it (fallback-check.mjs): its offsets moved back by that line.
    const shift = existsSync(file) ? Math.max(0, Number(served) - readFileSync(file, "utf8").length) : 0;
    r.run.push(...s.run.map(([a, b]) => [a - shift, b - shift]));
    for (const [k, [name, ran]] of s.fns) {
      const [a, b] = k.split(":").map((v) => Number(v) - shift);
      if (a < 0) continue;
      r.fns.set(`${a}:${b}`, [name, (r.fns.get(`${a}:${b}`)?.[1] ?? false) || ran]);
    }
    runs.set(url, r);
  }
}

/** Each line's [start, end) offsets and whether it holds code, outside comments. */
function lines(src) {
  const out = [];
  let inBlock = false;
  let at = 0;
  for (const text of src.split("\n")) {
    let code = "";
    for (let i = 0; i < text.length; i++) {
      if (inBlock) { if (text.startsWith("*/", i)) { inBlock = false; i++; } continue; }
      if (text.startsWith("/*", i)) { inBlock = true; i++; continue; }
      if (text.startsWith("//", i)) break;
      code += text[i];
    }
    out.push({ start: at, end: at + text.length, code: code.trim().length > 0, text });
    at += text.length + 1;
  }
  return out;
}

const ranAt = (run, at) => run.some(([s, e]) => s <= at && at < e);
const rows = {};
function count(file, src, run, fns, from = 0, to = src.length) {
  const row = rows[file] ?? { code: 0, ran: 0, never: [] };
  rows[file] = row;
  for (const l of lines(src)) {
    if (!l.code || l.start < from || l.start >= to) continue;
    row.code++;
    const first = l.start + l.text.search(/\S/);
    const inNever = fns && [...fns].some(([k, [, ran]]) => { const [a, b] = k.split(":").map(Number); return !ran && a < first && first < b; });
    if (run && ranAt(run, first) && !inNever) row.ran++;
  }
  if (!fns) return;
  for (const [k, [name, ran]] of fns) {
    const [a] = k.split(":").map(Number);
    if (ran || a < from || a >= to) continue;
    row.never.push(`${name || "(anonymous)"}:${src.slice(0, a).split("\n").length}`);
  }
}

for (const file of PRODUCT.filter((f) => !f.endsWith(".ts"))) {
  const r = runs.get(`/${file}`);
  count(file, readFileSync(path.join(ROOT, file), "utf8"), r?.run, r?.fns);
}
for (const bundle of BUNDLES) {
  if (!existsSync(path.join(ROOT, bundle))) {
    for (const ts of PRODUCT.filter((f) => f.endsWith(".ts") && f.startsWith(path.dirname(path.dirname(bundle))))) count(`${ts} (no bundle built)`, readFileSync(path.join(ROOT, ts), "utf8"));
    continue;
  }
  const src = readFileSync(path.join(ROOT, bundle), "utf8");
  const r = runs.get(`/${bundle}`);
  const heads = [...src.matchAll(/^\/\/ (\S+\.ts)$/gm)];
  heads.forEach((h, i) => {
    const ts = PRODUCT.find((f) => f.endsWith(`/${h[1]}`) && f.startsWith(path.dirname(path.dirname(bundle))));
    count(ts ? `${ts} (in ${path.basename(bundle)})` : `${h[1]} (in ${bundle})`, src, r?.run, r?.fns, h.index, heads[i + 1]?.index ?? src.length);
  });
}
writeFileSync(OUT, JSON.stringify(rows, null, 1));
let code = 0, ran = 0;
for (const [f, r] of Object.entries(rows).sort()) {
  code += r.code; ran += r.ran;
  console.log(`${f}\t${r.code}\t${r.ran}\t${r.code ? Math.round((100 * r.ran) / r.code) : 0}%\t${r.never.length} never`);
}
console.log(`total\t${code}\t${ran}\t${Math.round((100 * ran) / code)}%`);
