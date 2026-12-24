/**
 * The opening's order, deterministic: for each link form, the page's fetches, workers, worker messages and `boot` stamps in the
 * order viewer.js issues them, for two client roots, which must be equal; and three mutants of the second root, which must not.
 * The fixture: the contract's grey frame as a 24-frame HTJ2K series and its level series, each on a series server, beside an AV1
 * view's metadata that names them and dials the grey server, whose frames its decoder refuses; the metadata held 1.5 s. A stamp
 * set when the pair lands and a resize the layout asks are left out: their place is the network's and the layout's.
 * docs/client/evidence/opening-order.md
 *
 *   NODE_PATH=$(npm root -g) node lab/page-open/order-trace.mjs PARENT_ROOT [CHANGE_ROOT]
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import fs from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const [PARENT, CHANGE] = [process.argv[2], process.argv[3] ?? ROOT].map((r) => path.resolve(r));
const T = fs.mkdtempSync(path.join(os.tmpdir(), "order-trace-"));
const kids = [];
process.on("exit", () => { for (const k of kids) k.kill("SIGKILL"); fs.rmSync(T, { recursive: true, force: true }); });
const N = 24;
const HELD_MS = 1500;

async function serve(sbnd, name) {
  const [key, cert] = [`${T}/${name}-key.pem`, `${T}/${name}-cert.pem`];
  execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
    "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
  const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  const server = spawn(path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server"),
    ["--port", String(port), "--bind", "127.0.0.1", "--series", sbnd, "--cert-pem", cert, "--key-pem", key], { stdio: ["ignore", "pipe", "inherit"] });
  kids.push(server);
  await new Promise((resolve) => { let out = ""; server.stdout.on("data", (d) => (out += d) && /transport=/.test(out) && resolve()); });
  return { wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts", port };
}

const digest = fs.readFileSync(path.join(ROOT, "client/contract/frames/grey-16.xxh3"), "utf8").trim();
const exact = { frameCount: N, codec: "htj2k", width: 160, height: 160, bitsStored: 16, signed: false, photometric: "MONOCHROME2", sourceFingerprint: "0123456789abcdef",
  window: { center: [30000], width: [60000], function: "LINEAR" }, digests: { algorithm: "xxh3-64", frames: Array(N).fill(digest) } };
fs.mkdirSync(`${T}/frames`);
for (let i = 0; i < N; i++) fs.copyFileSync(path.join(ROOT, "client/contract/frames/grey-16.j2c"), `${T}/frames/${String(i).padStart(3, "0")}.htj2k`);
fs.writeFileSync(`${T}/grey.json`, JSON.stringify(exact));
const pack = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/pack-series");
execFileSync(pack, ["--metadata", `${T}/grey.json`, "--frames", `${T}/frames`, "--output", `${T}/grey.sbnd`], { stdio: "ignore" });
execFileSync("node", [path.join(ROOT, "scripts/level-series.mjs"), `${T}/frames`, `${T}/grey.json`, `${T}/grey-level`, "--pack", pack], { stdio: "ignore" });
const view = { ...exact, codec: "av1", lossy: { q: 8, g: 1, depth: 16 }, exactSeries: "grey" };
delete view.digests;
const [grey, level] = [await serve(`${T}/grey.sbnd`, "grey"), await serve(`${T}/grey-level.sbnd`, "level")];
const dialling = { wt_url: `https://127.0.0.1:${grey.port}/id/${Buffer.from("view").toString("hex")}`, cert_sha256: "" };
const FILES = {
  "/series/metadata": view, "/wt/dev-transport.json": grey, "/series/view/metadata": view, "/wt/view/dev-transport.json": dialling,
  "/series/grey/metadata": exact, "/wt/grey/dev-transport.json": grey,
  "/series/grey-level/metadata": JSON.parse(fs.readFileSync(`${T}/grey-level.metadata.json`)), "/wt/grey-level/dev-transport.json": level,
};
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm", ".json": "application/json" };

/** The page from `root`'s client/, the fixture's JSON, the metadata held. */
async function hostOf(root) {
  const host = createServer(async (req, res) => {
    const p = new URL(req.url, "http://h").pathname;
    const file = p === "/" ? "client/viewer/index.html" : p.startsWith("/client/") ? p.slice(1) : null;
    if (/^\/series\/.*metadata$/.test(p)) await new Promise((r) => setTimeout(r, HELD_MS));
    const body = FILES[p] ? JSON.stringify(FILES[p]) : file && fs.existsSync(path.join(root, file)) ? fs.readFileSync(path.join(root, file)) : null;
    res.writeHead(body === null ? 404 : 200, { "content-type": TYPES[path.extname(file ?? ".json")] ?? "application/octet-stream",
      "cross-origin-opener-policy": "same-origin", "cross-origin-embedder-policy": "require-corp", "cross-origin-resource-policy": "same-origin", "cache-control": "no-store" });
    res.end(body ?? undefined);
  });
  await new Promise((r) => host.listen(0, "127.0.0.1", r));
  return host;
}

/** In the page: each fetch, worker, worker message and `now()` stamp whose outermost viewer.js frame is the opening's, until the page's report listeners. */
function record(steps) {
  Error.stackTraceLimit = 50;
  const log = (globalThis.__trace = []);
  let open = true;
  const opening = (stack) => {
    const frames = stack.split("\n").filter((l) => /\/client\/viewer\/viewer\.js:/.test(l) && !/^\s*at async /.test(l));
    const outer = frames.at(-1)?.match(/^\s*at (?:async )?([\w$.]+) \(/)?.[1] ?? "";
    return frames.length > 0 && (outer === "" || steps.includes(outer));
  };
  const add = (e, stack = new Error().stack) => open && opening(stack) && log.push(e);
  const fetch0 = globalThis.fetch;
  globalThis.fetch = function (u, ...rest) {
    const p = new URL(u instanceof Request ? u.url : String(u), location).pathname;
    add(`fetch ${p}`);
    const r = fetch0.call(this, u, ...rest);
    if (/^\/series\/.*metadata$/.test(p)) r.then(() => open && log.push(`landed ${p}`));
    return r;
  };
  const Worker0 = globalThis.Worker;
  globalThis.Worker = function (u, o) {
    add(`worker ${new URL(String(u), location).pathname}`);
    return new Worker0(u, o);
  };
  globalThis.Worker.prototype = Worker0.prototype;
  const post0 = Worker0.prototype.postMessage;
  Worker0.prototype.postMessage = function (m, ...rest) {
    add(`post ${m?.kind}`);
    return post0.call(this, m, ...rest);
  };
  const now0 = performance.now.bind(performance);
  performance.now = () => {
    const stack = new Error().stack;
    const caller = stack.split("\n").slice(3).find((l) => /\/client\//.test(l)) ?? "";
    const line = /viewer\.js:(\d+)/.exec(caller)?.[1];
    if (line && /\/client\/view\/clock\.js:/.test(stack.split("\n")[2])) add(`stamp ${line}`, stack);
    return now0();
  };
  const listen0 = Document.prototype.addEventListener;
  Document.prototype.addEventListener = function (type, ...rest) {
    if (type === "visibilitychange" && /\/client\/viewer\/viewer\.js:/.test(new Error().stack.split("\n")[2])) setTimeout(() => (open = false), 0);
    return listen0.call(this, type, ...rest);
  };
  addEventListener("error", () => setTimeout(() => (open = false), 0));
}

const STEPS = ["refuse", "dialChecked", "dialEarly", "startOf", "delivered", "pairFetched", "connectView", "connectExact", "panelsOn"];
const ARMS = {
  pair: "", dialling: `?series=view&port=${grey.port}&n=${N}&size=160x160&bits=16&lossy=8.1.16&fp=${exact.sourceFingerprint}`,
  exact: "?delivery=exact", level: "?delivery=level", "on demand": "?preset=on-demand", wider: "?preset=wider",
  "after the connect": "?delivery=exact&preset=on-demand&metrics=1",
};
const browser = await chromium.launch({ args: ["--ignore-certificate-errors"] });

/** One arm's trace on `root`, each stamp named by the text of its viewer.js line. */
async function traced(root, query) {
  const src = fs.readFileSync(path.join(root, "client/viewer/viewer.js"), "utf8").split("\n");
  const host = await hostOf(root);
  const context = await browser.newContext({ viewport: query.includes("level") ? { width: 70, height: 400 } : { width: 1024, height: 768 } });
  const tab = await context.newPage();
  tab.on("pageerror", () => {});
  await tab.addInitScript(record, STEPS);
  await tab.goto(`http://127.0.0.1:${host.address().port}/${query}`);
  await tab.waitForTimeout(HELD_MS + 4000);
  const trace = await tab.evaluate(() => globalThis.__trace);
  await context.close();
  host.close();
  return trace.map((e) => e.replace(/^stamp (\d+)$/, (_, l) => `stamp ${src[l - 1].match(/\b(boot\.\w+|openedAt)\b/)?.[1] ?? src[l - 1].trim()}`))
    .filter((e) => e !== "stamp boot.pair" && e !== "post size");
}

/** `root`'s client/ copied with viewer.js changed by `edit`. */
function mutant(name, edit) {
  const dir = path.join(T, name);
  fs.cpSync(path.join(CHANGE, "client"), path.join(dir, "client"), { recursive: true, dereference: true });
  const f = path.join(dir, "client/viewer/viewer.js");
  const src = fs.readFileSync(f, "utf8");
  const out = edit(src);
  if (out === src) throw new Error(`mutant ${name} changed nothing`);
  fs.writeFileSync(f, out);
  return dir;
}
const move = (src, line, after) => {
  if (!src.includes(line) || !src.includes(after)) throw new Error(`no ${JSON.stringify(line)} or ${JSON.stringify(after)}`);
  return src.replace(line, "").replace(after, after + line);
};
const MUTANTS = {
  "boot after the metadata": mutant("m1", (s) => move(s, "const booted = View.boot();\n", "boot.metadata = now();\n")),
  "pairing after connect": mutant("m2", (s) => move(s, s.match(/const pairing = pairFetched\(meta\);\n.*\npairing\.catch\(\(\) => \{\}\);\n/)[0], "await connectView();\n")),
  "dial after the metadata": mutant("m3", (s) => s.replace("const dialled = dial && await dialEarly(dial)", "await globalThis.viewerMetadata;\nconst dialled = dial && await dialEarly(dial)")),
};

let failed = 0;
const rows = [];
for (const [arm, query] of Object.entries(ARMS)) {
  const [a, b] = [await traced(PARENT, query), await traced(CHANGE, query)];
  const same = JSON.stringify(a) === JSON.stringify(b);
  failed += !same;
  rows.push({ arm, parent: a, change: b });
  console.log(`${same ? "same" : "DIFFERENT"}: ${arm}, ${a.length} events${same ? "" : `\n  parent ${a.join(" | ")}\n  change ${b.join(" | ")}`}`);
}
for (const [name, dir] of Object.entries(MUTANTS)) {
  const changed = [];
  for (const [arm, query] of Object.entries(ARMS)) {
    const m = await traced(dir, query);
    if (JSON.stringify(m) !== JSON.stringify(rows.find((r) => r.arm === arm).change)) changed.push(arm);
  }
  failed += !changed.length;
  console.log(`${changed.length ? "killed" : "SURVIVED"}: mutant ${name}${changed.length ? ` (${changed.join(", ")})` : ""}`);
}
if (process.env.ROWS) fs.writeFileSync(process.env.ROWS, JSON.stringify(rows, null, 1));
await browser.close();
process.exit(failed ? 1 : 0);
