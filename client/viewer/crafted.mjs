/**
 * A crafted link to the product's page is refused: each lab parameter, opened on a host that does not serve lab/
 * as the web image does not, stops the page before it fetches, imports or dials what the link names. On a host that
 * serves lab/ the same parameters are honoured, which shows the test would see them. A transport file or a `?client=`
 * naming a client the page does not know is refused by name, before the WASM client's code is fetched or anything
 * dialled; `?client=ws` dials the transport file's URL over a WebSocket, and no QUIC, under the deploy's policy.
 * The page's own refusals keep their words and their order.
 * client/README.md §The viewer
 *
 *   NODE_PATH=$(npm root -g) node client/viewer/crafted.mjs
 */
import { execFileSync } from "node:child_process";
import { createSocket } from "node:dgram";
import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { udpAndTcpOnOnePort } from "./one-port.mjs";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".wasm": "application/wasm" };

/** A UDP port that records whether anything dialled it. */
function recording(s) {
  s.dialled = false;
  s.on("message", () => (s.dialled = true));
  return s;
}
const crafted = recording(createSocket("udp4"));
await new Promise((r) => crafted.bind(0, "127.0.0.1", r));
/** The honest UDP port, and TCP on its number, where a WebSocket to the transport file's URL connects. */
const { udp: honestUdp, tcp: honestTcp } = await udpAndTcpOnOnePort((s) => {
  honestTcp.dialled = true;
  s.destroy();
});
const honest = recording(honestUdp);

/** The web image's Content-Security-Policy for the transport file's URL, its origins written by the entrypoint's own `origin`. */
function deployPolicy() {
  const origin = readFileSync(path.join(ROOT, "deploy/nginx/entrypoint.sh"), "utf8").match(/^origin\(\) \{.*\}$/m)[0];
  const origins = execFileSync("sh", ["-c", `${origin}; origin "$1"`, "sh", `https://127.0.0.1:${honest.address().port}/`], { encoding: "utf8" });
  const template = readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8");
  return template.match(/Content-Security-Policy "([^"]*)"/)[1].replace("${WT_ORIGINS}", origins);
}

/** The image's shape: the page, client/, the metadata and the transport file; lab/ only when `serveLab`, the deploy's policy when `policy`. */
const requests = [];
let serveLab = false;
let client;
let policy;
const host = createServer(async (req, res) => {
  const url = new URL(req.url, "http://x").pathname;
  requests.push(url);
  const headers = { "Cross-Origin-Opener-Policy": "same-origin", "Cross-Origin-Embedder-Policy": "require-corp", "Cross-Origin-Resource-Policy": "same-origin",
    ...(policy && { "Content-Security-Policy": policy }) };
  let body = null;
  if (/^\/series\/([\w-]+\/)?metadata$/.test(url)) body = JSON.stringify({ frameCount: 2, codec: "htj2k" });
  else if (/^\/wt\/([\w-]+\/)?dev-transport\.json$/.test(url)) body = JSON.stringify({ wt_url: `https://127.0.0.1:${honest.address().port}/`, cert_sha256: "0".repeat(64), client });
  else if (url.startsWith("/client/") || (serveLab && url.startsWith("/lab/")) || url === "/") {
    body = await readFile(path.join(ROOT, url === "/" ? "client/viewer/index.html" : url)).catch(() => null);
  }
  if (body === null) return res.writeHead(404, headers).end();
  res.writeHead(200, { ...headers, "Content-Type": TYPES[path.extname(url)] ?? (url === "/" ? "text/html" : "application/json") }).end(body);
});
await new Promise((r) => host.listen(0, "127.0.0.1", r));
const base = `http://127.0.0.1:${host.address().port}/`;

const LINKS = {
  wt: { wt: `https://127.0.0.1:${crafted.address().port}/`, hash: "0".repeat(64) },
  metadata: { metadata: "/crafted/metadata.json" },
  "opts.transport": { opts: JSON.stringify({ transport: "/crafted/transport.js" }) },
  "opts.decoder": { opts: JSON.stringify({ decoder: { glue: "/crafted/glue.js", wasm: "/crafted/glue.wasm", dir: "/crafted" } }) },
  post: { post: `${base}crafted/` },
  origin: { origin: "navigation" },
  check: { check: "1" },
  trace: { trace: "sawtooth" },
  settle: { settle: "read" },
  after: { preset: "on-demand", after: "3" },
  held: { held: "8" },
};

const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
const failures = [];

/** The page opened on `query`, in a browser without `WebTransport` unless `webTransport`: its status line, what it fetched under /crafted/, and which ports it dialled, over UDP or TCP. */
async function open(query, webTransport = true) {
  requests.length = 0;
  honest.dialled = crafted.dialled = honestTcp.dialled = false;
  const tab = await browser.newPage();
  tab.on("pageerror", () => {});
  if (!webTransport) await tab.addInitScript(() => delete globalThis.WebTransport);
  await tab.goto(`${base}?${new URLSearchParams(query)}`);
  const t0 = Date.now();
  while (Date.now() - t0 < 5000 && !honest.dialled && !crafted.dialled && !honestTcp.dialled && !requests.some((r) => r.startsWith("/crafted/"))) {
    if (/refused/.test(await tab.textContent("#status"))) break;
    await new Promise((r) => setTimeout(r, 50));
  }
  // A dial, once the page has passed the point where it would refuse, follows within a few ms; a second is ample.
  await new Promise((r) => setTimeout(r, 1000));
  const seen = { status: await tab.textContent("#status"), fetched: requests.filter((r) => r.startsWith("/crafted/")), honest: honest.dialled, crafted: crafted.dialled,
    wasm: requests.filter((r) => r.startsWith("/client/transport/wasm/")), tcp: honestTcp.dialled, wsBundle: requests.includes("/client/transport/ts/dist/ws-session.js") };
  await tab.close();
  return seen;
}

policy = deployPolicy();
const plain = await open({});
if (!plain.honest || plain.crafted || plain.tcp || plain.wsBundle) failures.push(`a plain link did not dial the transport file's URL alone: ${JSON.stringify(plain)}`);

const ws = await open({ client: "ws" });
const overTcp = ws.tcp && !ws.honest && !ws.crafted && ws.status.includes("client ws");
console.log(`${overTcp ? "ok  " : "FAIL"} ?client=ws dials the transport file's URL over a WebSocket alone: ${JSON.stringify(ws)}`);
if (!overTcp) failures.push(`?client=ws did not reach the WebSocket client`);

/** Without `WebTransport`, as Safari before 26.4, a link that names no client dials the WebSocket, whichever WebTransport client the transport file names; a named one is kept, and so is the app's client the file names. */
const DIAL = { series: "x", port: String(honest.address().port), n: "2", size: "8x8", bits: "16", lossy: "8.1.8", fp: "0123456789abcdef" };
for (const [named, query, webTransport, want] of [
  ["ts", {}, false, "ws"], ["wasm", {}, false, "ws"], [undefined, {}, false, "ws"], ["ts", DIAL, false, "ws"],
  ["ts", {}, true, "ts"], ["ts", { client: "ts" }, false, "ts"], ["app", {}, false, "app"],
]) {
  client = named;
  const r = await open(query, webTransport);
  const ok = r.status.includes(`client ${want}`) && !/refused/.test(r.status) && r.tcp === (want === "ws") && !r.crafted && !r.wasm.length && (want !== "ts" || r.honest);
  const what = `${query === DIAL ? "a dialling link" : Object.keys(query).length ? `?${new URLSearchParams(query)}` : "a plain link"}, a transport file naming ${named}, ${webTransport ? "with" : "without"} WebTransport`;
  console.log(`${ok ? "ok  " : "FAIL"} ${what} dials client ${want}: ${JSON.stringify(r)}`);
  if (!ok) failures.push(`${what} did not dial client ${want}`);
}
client = undefined;
policy = undefined;

for (const [name, query] of Object.entries(LINKS)) {
  const r = await open(query);
  const ok = /refused/.test(r.status) && !r.fetched.length && !r.crafted && !r.honest;
  console.log(`${ok ? "ok  " : "FAIL"} ?${name} on the product's host: ${JSON.stringify(r)}`);
  if (!ok) failures.push(`?${name} was not refused`);
}

for (const name of ["rust", "toString"]) {
  client = name;
  const r = await open({});
  const ok = r.status.includes(`refused: client "${name}"`) && !r.wasm.length && !r.honest && !r.crafted;
  console.log(`${ok ? "ok  " : "FAIL"} a transport file naming client "${name}": ${JSON.stringify(r)}`);
  if (!ok) failures.push(`client "${name}" was not refused by name with nothing loaded`);
}
client = undefined;
{
  const r = await open({ client: "rust" });
  const ok = r.status.includes(`refused: client "rust"`) && !r.wasm.length && !r.honest && !r.crafted && !r.tcp;
  console.log(`${ok ? "ok  " : "FAIL"} ?client=rust: ${JSON.stringify(r)}`);
  if (!ok) failures.push(`?client=rust was not refused by name with nothing loaded`);
}

/** The page's own refusals, each by its words, and in their order: the series' name, the data usage preset, the dialling link. */
const RETIRED = (name) => `refused: ?${name} — ?preset= names the data usage: on-demand, nearby, wider, whole-series`;
const ORDER = [
  [{ fill: "0" }, RETIRED("fill")],
  [{ window: "v0" }, RETIRED("window")],
  [{ port: "4433" }, "refused: a dialling link without n, size, bits, lossy, fp"],
  [{ series: "a b", fill: "0" }, `refused: series "a b" — one name of letters, digits, _ and -`],
  [{ window: "v0", fill: "0", port: "4433" }, RETIRED("fill")],
];
for (const [query, want] of ORDER) {
  const r = await open(query);
  const ok = r.status === `error: ${want}` && !r.honest && !r.crafted && !r.tcp;
  console.log(`${ok ? "ok  " : "FAIL"} ?${new URLSearchParams(query)} refused as "${want}": ${JSON.stringify(r)}`);
  if (!ok) failures.push(`?${new URLSearchParams(query)} was not refused as "${want}"`);
}

// A link from before the one view opens the one view.
const stale = await open({ view: "page" });
const opens = stale.honest && !/refused/.test(stale.status);
console.log(`${opens ? "ok  " : "FAIL"} ?view=page opens the one view: ${JSON.stringify(stale)}`);
if (!opens) failures.push(`?view=page did not open the one view`);

serveLab = true;
for (const name of ["wt", "metadata"]) {
  const r = await open(LINKS[name]);
  const ok = name === "wt" ? r.crafted && !r.honest : r.fetched.includes("/crafted/metadata.json");
  console.log(`${ok ? "ok  " : "FAIL"} ?${name} on a host serving lab/, honoured: ${JSON.stringify(r)}`);
  if (!ok) failures.push(`?${name} was not honoured where lab/ is served`);
}

await browser.close();
host.close();
honest.close();
honestTcp.close();
crafted.close();
for (const f of failures) console.log(`FAIL: ${f}`);
console.log(failures.length ? `crafted links: ${failures.length} failing` : `crafted links: ${Object.keys(LINKS).length} refused on the product's host, honoured where lab/ is served; 3 unknown clients refused; ${ORDER.length} page refusals in their order; ?client=ws over a WebSocket; without WebTransport, an unnamed client over a WebSocket, the file's app kept`);
process.exit(failures.length ? 1 : 0);
