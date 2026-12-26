// Preloaded (NODE_OPTIONS=--require) into any script that drives Chromium through playwright: every page and every worker
// under V8's precise block coverage, merged into $JS_COVERAGE_DIR/<pid>.json at exit. docs/what-the-product-runs.md §Tools
const { readFileSync, writeFileSync } = require("node:fs");
const Module = require("node:module");
const path = require("node:path");

const OUT = process.env.JS_COVERAGE_DIR;
const POLL_MS = 200;
// "<session>:<scriptId>" → { url, length, run: [start, end][] where the innermost range counted in some take, fns: "start:end" → [name, ran] }.
const scripts = new Map();
const sessions = new Set();
let opened = 0;

function merged(spans) {
  const out = [];
  for (const [a, b] of spans.sort((x, y) => x[0] - y[0])) {
    if (out.length && a <= out.at(-1)[1]) out.at(-1)[1] = Math.max(out.at(-1)[1], b);
    else out.push([a, b]);
  }
  return out;
}

/** Each take resets V8's counts, and a block equal to its parent goes unreported: resolve within the take, then union. */
function innermostRun(ranges) {
  const sorted = [...ranges].sort((a, b) => a.startOffset - b.startOffset || b.endOffset - a.endOffset);
  const out = [];
  const stack = [];
  let pos = 0;
  const emit = (to, count) => { if (count > 0 && to > pos) out.push([pos, to]); pos = Math.max(pos, to); };
  for (const r of sorted) {
    while (stack.length && stack.at(-1).endOffset <= r.startOffset) { const top = stack.pop(); emit(top.endOffset, top.count); }
    if (stack.length) emit(r.startOffset, stack.at(-1).count);
    pos = r.startOffset;
    stack.push(r);
  }
  while (stack.length) { const top = stack.pop(); emit(top.endOffset, top.count); }
  return out;
}

/** Spans less every hole in them. */
function without(spans, holes) {
  let out = spans;
  for (const [h0, h1] of holes) out = out.flatMap(([a, b]) => (b <= h0 || h1 <= a ? [[a, b]] : [[a, h0], [h1, b]].filter(([x, y]) => x < y)));
  return out;
}

function add(session, result) {
  for (const s of result) {
    if (!s.url.startsWith("http")) continue;
    const id = `${session}:${s.scriptId}`;
    const seen = scripts.get(id) ?? { url: new URL(s.url).pathname, length: 0, run: [], fns: new Map() };
    scripts.set(id, seen);
    // A take reports only what ran since the last: the script's length is the largest end any take reports.
    seen.length = Math.max(seen.length, ...s.functions.map((f) => f.ranges[0].endOffset));
    for (const f of s.functions) {
      const k = `${f.ranges[0].startOffset}:${f.ranges[0].endOffset}`;
      seen.fns.set(k, [f.functionName, (seen.fns.get(k)?.[1] ?? false) || f.ranges[0].count > 0]);
    }
    const ranges = s.functions.flatMap((f) => f.ranges);
    if (ranges.some((r) => r.count > 0)) seen.run = merged([...seen.run, ...innermostRun(ranges)]);
  }
}

/** Starts coverage on a CDP session; its sends are ordered, so a resume sent after them runs the target covered. */
function cover(send) {
  const target = {};
  const session = opened++;
  const started = Promise.all([send("Profiler.enable"), send("Profiler.startPreciseCoverage", { callCount: true, detailed: true })]);
  target.take = async () => {
    try { await started; add(session, (await send("Profiler.takePreciseCoverage")).result); } catch { sessions.delete(target); }
  };
  sessions.add(target);
  return started;
}

// playwright resumes a worker as soon as it attaches, so only its own session can start coverage first.
const WORKER_ATTACH = 'session2._sendMayFail("Runtime.enable");\n        this._crPage._networkManager';
const loadJs = Module._extensions[".js"];
Module._extensions[".js"] = function (module, filename) {
  if (!filename.endsWith(path.join("playwright-core", "lib", "coreBundle.js"))) return loadJs(module, filename);
  const source = readFileSync(filename, "utf8");
  if (!source.includes(WORKER_ATTACH)) throw new Error(`browser-coverage: playwright's worker attach not found in ${filename}`);
  module._compile(source.replace(WORKER_ATTACH, `globalThis.__coverWorker(session2);\n        ${WORKER_ATTACH}`), filename);
};
globalThis.__coverWorker = (session) => { cover((m, p) => session.send(m, p)).catch(() => {}); };

const takeAll = () => Promise.all([...sessions].map((t) => t.take()));
setInterval(takeAll, POLL_MS).unref();

function wrapContext(context) {
  const newPage = context.newPage.bind(context);
  context.newPage = async (...a) => {
    const page = await newPage(...a);
    const cdp = await context.newCDPSession(page);
    await cover((m, p) => cdp.send(m, p));
    const closePage = page.close.bind(page);
    page.close = async (...b) => { await takeAll(); return closePage(...b); };
    return page;
  };
  const close = context.close.bind(context);
  context.close = async (...a) => { await takeAll(); return close(...a); };
  return context;
}

function wrapBrowser(browser) {
  const newContext = browser.newContext.bind(browser);
  browser.newContext = async (...a) => wrapContext(await newContext(...a));
  browser.newPage = async (...a) => (await browser.newContext(...a)).newPage();
  const close = browser.close.bind(browser);
  browser.close = async (...a) => { await takeAll(); return close(...a); };
  return browser;
}

const { chromium } = require(require.resolve("playwright", { paths: [process.cwd(), ...(process.env.NODE_PATH ?? "").split(":")] }));
const launch = chromium.launch.bind(chromium);
chromium.launch = async (...a) => wrapBrowser(await launch(...a));

process.on("exit", () => {
  if (!OUT || !scripts.size) return;
  const byFile = new Map();
  for (const s of scripts.values()) {
    const key = `${s.url}@${s.length}`;
    const f = byFile.get(key) ?? { run: [], fns: new Map() };
    byFile.set(key, f);
    for (const [k, [name, ran]] of s.fns) f.fns.set(k, [name, (f.fns.get(k)?.[1] ?? false) || ran]);
    f.run = merged([...f.run, ...s.run]);
  }
  const rows = {};
  // A take that falls while an async function awaits counts its continuation as one block, over the functions it
  // holds that never ran (V8 leaves them out of that take): a function no take ran ran none of its lines.
  for (const [key, f] of byFile) {
    const never = [...f.fns].filter(([, [, ran]]) => !ran).map(([k]) => k.split(":").map(Number));
    rows[key] = { run: without(f.run, never), fns: [...f.fns] };
  }
  writeFileSync(path.join(OUT, `${process.pid}.json`), JSON.stringify(rows));
});
