/**
 * The coverage preload sees what runs and what does not, on the page and in a worker it starts: a page whose script
 * calls `ranOnPage` and never `neverOnPage`, and starts a worker that calls `ranInWorker` and never `neverInWorker`
 * (asked by a message, as the product's workers are), each reported as such; and a function defined after an `await`
 * and never called is not run though a take fell during the await (V8 then counts the continuation as one block).
 *
 *   node lab/coverage/browser-coverage.test.mjs
 */
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import assert from "node:assert/strict";

const T = mkdtempSync(path.join(tmpdir(), "coverage-test-"));
const out = path.join(T, "out");
execFileSync("mkdir", [out]);
writeFileSync(path.join(T, "page.js"), `function ranOnPage() { return 1; }
function neverOnPage() { return 2; }
async function awaitsATake() {
  await new Promise((r) => setTimeout(r, 450));
  function neverAfterAwait() {
    return 5;
  }
  return 6;
}
ranOnPage();
const w = new Worker("/worker.js");
w.onmessage = async (e) => { await awaitsATake(); document.title = "done " + e.data; };
w.postMessage("go");
`);
writeFileSync(path.join(T, "worker.js"), `function ranInWorker() { return 3; }
function neverInWorker() { return 4; }
self.onmessage = () => postMessage(ranInWorker());
self.never = neverInWorker;
`);
writeFileSync(path.join(T, "index.html"), `<!doctype html><script src="/page.js"></script>`);
writeFileSync(path.join(T, "drive.mjs"), `
import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const host = createServer((req, res) => {
  const f = req.url === "/" ? "index.html" : req.url.slice(1);
  res.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : "text/html" }).end(readFileSync(${JSON.stringify(T)} + "/" + f));
});
await new Promise((r) => host.listen(0, "127.0.0.1", r));
const { chromium } = createRequire(process.cwd() + "/")("playwright");
const browser = await chromium.launch();
const tab = await (await browser.newContext()).newPage();
await tab.goto("http://127.0.0.1:" + host.address().port + "/");
await tab.waitForFunction(() => document.title === "done 3");
await browser.close();
host.close();
`);
const preload = path.join(path.dirname(new URL(import.meta.url).pathname), "browser-coverage.cjs");
execFileSync("node", [path.join(T, "drive.mjs")], { env: { ...process.env, NODE_OPTIONS: `--require ${preload}`, JS_COVERAGE_DIR: out }, stdio: "inherit" });

const [file] = readdirSync(out);
const rows = JSON.parse(readFileSync(path.join(out, file)));
const ran = (url, name) => {
  const src = readFileSync(path.join(T, url), "utf8");
  const all = Object.entries(rows).filter(([k]) => k.startsWith(`/${url}@`)).map(([, row]) => row);
  const at = src.search(new RegExp(`(async )?function ${name}`));
  const fns = all.flatMap((row) => row.fns.filter(([k]) => Number(k.split(":")[0]) === at));
  assert.ok(fns.length, `${name} reported`);
  const fnRan = fns.some(([, [, r]]) => r);
  const opens = src.indexOf("{", at) + 1;
  const body = opens + src.slice(opens).search(/\S/);
  const lineRun = all.some((row) => row.run.some(([a, b]) => a <= body && body < b));
  assert.equal(fnRan, lineRun, `${name}: the function and its body agree, over every row of its file`);
  assert.deepEqual(Object.keys(rows).filter((k) => k.startsWith(`/${url}@`)), [`/${url}@${src.length}`], `${url}: one row, keyed by its length`);
  return fnRan;
};
assert.equal(ran("page.js", "ranOnPage"), true);
assert.equal(ran("page.js", "neverOnPage"), false);
assert.equal(ran("page.js", "awaitsATake"), true);
assert.equal(ran("page.js", "neverAfterAwait"), false);
assert.equal(ran("worker.js", "ranInWorker"), true);
assert.equal(ran("worker.js", "neverInWorker"), false);
console.log("ok: a page's and a worker's run and unrun functions each reported as such, a function defined after an await too");
