/**
 * The client's code under three header policies at a page open, on the product's viewer under nginx: today's headers,
 * `no-cache` on every response, and the build key. docs/client/evidence/stale-client-code.md §Its cost at an open.
 *
 *   NODE_PATH=$(npm root -g) node lab/page-open/header-policy.mjs [rounds]
 *
 * RTTS= (default 40,80); ROWS=FILE keeps every open; NGINX_ROOT=DIR as deploy/nginx/client-key.test.mjs.
 * A cell is one policy at one round trip in a fresh profile: cold, warm, then one module changed and deployed, opened again.
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync, spawn } from "node:child_process";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { order } from "../order.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const ROUNDS = Number(process.argv[2] || 3);
const RTTS = (process.env.RTTS || "40,80").split(",").map(Number);
const NGINX_ROOT = process.env.NGINX_ROOT;
const NGINX = NGINX_ROOT ? path.join(NGINX_ROOT, "usr/sbin/nginx") : "nginx";
const POLICIES = ["today", "no-cache", "key"];
const T = fs.mkdtempSync(path.join(os.tmpdir(), "policy-"));
fs.chmodSync(T, 0o755); // nginx started as root reads as nobody
const kids = [];
const start = (cmd, args, log) => {
  const p = spawn(cmd, args, { cwd: ROOT, stdio: ["ignore", log, log] });
  kids.push(p);
  return p;
};
process.on("exit", () => {
  for (const p of kids) p.kill();
  if (!process.env.KEEP) fs.rmSync(T, { recursive: true, force: true });
});
const out = (name) => fs.openSync(path.join(T, name), "a");
const aged = (f, ms) => fs.utimesSync(f, new Date(Date.now() - ms), new Date(Date.now() - ms));
const DAY = 86400e3;

execFileSync("cargo", ["build", "-q", "-p", "series-server", "-p", "pack-series"], { cwd: ROOT });
const BIN = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "debug");
execFileSync("bash", ["-c", `openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout ${T}/key.pem -out ${T}/cert.pem \
  -days 2 -nodes -subj '/CN=localhost' -addext 'subjectAltName=IP:127.0.0.1' 2>/dev/null`]);
const hash = execFileSync("bash", ["-c", `openssl x509 -in ${T}/cert.pem -outform DER | openssl dgst -sha256 | awk '{print $2}'`]).toString().trim();

// The series run.mjs opens: twelve HTJ2K frames of lab/fixtures/decode_c512 (lab/scripts/gen_htj2k_fixtures.sh).
const FRAMES = 12;
fs.mkdirSync(path.join(T, "frames"));
const src = path.join(ROOT, "lab/fixtures/decode_c512");
const codestreams = fs.readdirSync(src).filter((f) => f.endsWith(".j2c")).sort();
if (!codestreams.length) throw new Error(`no codestreams in ${src}: lab/scripts/gen_htj2k_fixtures.sh c512`);
for (let i = 0; i < FRAMES; i++) fs.copyFileSync(path.join(src, codestreams[i % codestreams.length]), path.join(T, "frames", `${String(i).padStart(3, "0")}.htj2k`));
fs.mkdirSync(path.join(T, "studies"));
const META = path.join(T, "studies/s.metadata.json");
fs.writeFileSync(META, JSON.stringify({ frameCount: FRAMES }));
execFileSync(path.join(BIN, "pack-series"), ["--metadata", META, "--frames", path.join(T, "frames"), "--output", path.join(T, "series.sbnd")]);
aged(META, DAY);

const SRV = 31801, UDP_IN = 31802, TCP_IN = 31803;
start(path.join(BIN, "series-server"), ["--port", String(SRV), "--series", path.join(T, "series.sbnd"),
  "--cert-pem", path.join(T, "cert.pem"), "--key-pem", path.join(T, "key.pem")], out("server.log"));

// The viewer posts its result to the lab's collector, which the CSP lets it reach beside the transport.
let posted = () => {};
const collector = createServer((req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    if (req.url === "/result") posted(JSON.parse(body));
    res.writeHead(200, { "Access-Control-Allow-Origin": "*" }).end();
  });
});
await new Promise((r) => collector.listen(0, "127.0.0.1", r));

/** One policy's site: the dev web set (the viewer's result hook is lab/), every file a day old, its nginx on its own port. */
const sites = Object.fromEntries(POLICIES.map((policy, i) => {
  const dir = path.join(T, policy);
  const site = { policy, dir, srv: path.join(dir, "srv"), port: 31810 + i, log: path.join(dir, "access.log") };
  fs.mkdirSync(path.join(site.srv, "wt"), { recursive: true });
  const wt = path.join(site.srv, "wt/dev-transport.json");
  fs.writeFileSync(wt, JSON.stringify({ wt_url: `https://127.0.0.1:${UDP_IN}/`, cert_sha256: hash }));
  aged(wt, DAY);
  let conf = fs.readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8")
    .replace(/\$\{SERIES\}/g, "s").replace(/\$\{TLS_LISTEN\}|\$\{WEBSOCKET\}/g, "")
    .replace(/\$\{WT_ORIGINS\}/g, `https://127.0.0.1:${UDP_IN} http://127.0.0.1:${collector.address().port}`).replace(/\$\{HTTP_LISTEN\}/g, `127.0.0.1:${site.port}`)
    .replaceAll("/srv/wt-pacs", site.srv).replace("/studies/", `${T}/studies/`)
    .replace("/etc/nginx/mime.types", NGINX_ROOT ? path.join(NGINX_ROOT, "etc/nginx/mime.types") : "/etc/nginx/mime.types");
  if (policy === "no-cache") conf = conf.replace(/default\s+"";/, "default             no-cache;");
  fs.writeFileSync(path.join(dir, "server.conf"), conf);
  fs.mkdirSync(path.join(dir, "tmp"));
  fs.writeFileSync(path.join(dir, "nginx.conf"), `pid ${dir}/nginx.pid;\nevents {}\nhttp {\n  log_format sent '$request_uri $status $bytes_sent';\n` +
    `  access_log ${site.log} sent;\n  default_type application/octet-stream;\n` +
    ["client_body", "proxy", "fastcgi", "uwsgi", "scgi"].map((d) => `  ${d}_temp_path ${dir}/tmp;\n`).join("") + `  include ${dir}/server.conf;\n}\n`);
  return [policy, site];
}));

/** A build in place: the tree's files, build 2 with one byte appended to screen.js; keyed at build and kept at start under the key. */
function deploy(site, build) {
  fs.rmSync(path.join(site.srv, "client"), { recursive: true, force: true });
  fs.rmSync(path.join(site.srv, "lab"), { recursive: true, force: true });
  execFileSync(path.join(ROOT, "deploy/web-files.sh"), [site.srv], { env: { ...process.env, WEB_SET: "dev" } });
  fs.cpSync(path.join(ROOT, "client/transport/ts/dist"), path.join(site.srv, "client/transport/ts/dist"), { recursive: true });
  if (build === 2) fs.appendFileSync(path.join(site.srv, "client/viewer/screen.js"), "\n");
  if (site.policy === "key") execFileSync(path.join(ROOT, "deploy/nginx/client-key.sh"), [site.srv]);
  // Build 1 a day old, as a deploy a day ago; build 2 just made.
  for (const top of ["client", "lab"]) for (const f of fs.readdirSync(path.join(site.srv, top), { recursive: true })) aged(path.join(site.srv, top, f), build === 1 ? DAY : 0);
  if (site.policy === "key") execFileSync(path.join(ROOT, "deploy/nginx/keep-client.sh"), [site.srv]);
}
for (const site of Object.values(sites)) {
  deploy(site, 1);
  start(NGINX, ["-e", path.join(site.dir, "error.log"), "-c", path.join(site.dir, "nginx.conf"), "-g", "daemon off;"], out(`nginx-${site.policy}.log`));
}

const viewerUrl = () => `http://127.0.0.1:${TCP_IN}/?${new URLSearchParams({ opts: "{}", post: `http://127.0.0.1:${collector.address().port}/`, origin: "navigation" })}`;
await new Promise((r) => setTimeout(r, 1500));

/** What the site sent for one open, the lab's hook and its posts left out: the page, its code and the series' JSON, and how many answered 304. */
function sentBy(site) {
  // The hook's modules (lab/) import clock.js unkeyed, which no product page does: theirs under the key is left out too.
  const hook = ([u]) => u.startsWith("/lab/") || (site.policy === "key" && u.startsWith("/client/") && !/^\/client\/[0-9a-f]{16}\//.test(u));
  const lines = fs.readFileSync(site.log, "utf8").split("\n").filter(Boolean).map((l) => l.split(" ")).filter((l) => !hook(l));
  const code = lines.filter(([u]) => u.startsWith("/client/"));
  const sum = (ls) => ls.reduce((n, [, , b]) => n + Number(b), 0);
  return { requests: lines.length, bytes: sum(lines), code: code.length, notModified: code.filter(([, s]) => s === "304").length, codeBytes: sum(code),
    asked: lines.map(([u, s]) => `${u.replace(/^\/client\/[0-9a-f]{16}\//, "/client/<key>/")} ${s}`) };
}

async function open(ctx, site) {
  fs.writeFileSync(site.log, "");
  execFileSync(NGINX, ["-c", path.join(site.dir, "nginx.conf"), "-s", "reopen"]);
  const page = await ctx.newPage();
  const result = new Promise((resolve, reject) => {
    posted = resolve;
    setTimeout(() => reject(new Error("no result in 60 s")), 60000);
  });
  await page.goto(viewerUrl(), { waitUntil: "commit" });
  const r = await result;
  await page.waitForTimeout(500);
  await page.close();
  if (r.error || r.failures?.length) throw new Error(r.error ?? r.failures[0].reason);
  const o = { firstPicture: Math.round(r.firstShown - r.issuedAt), ...sentBy(site) };
  process.stderr.write(`${site.policy}: ${o.firstPicture} ms, ${o.requests} requests\n`);
  return o;
}

const rows = [];
let voided = 0;
const CELLS = POLICIES.flatMap((policy) => RTTS.map((rtt) => ({ policy, rtt })));
for (let round = 0; round < ROUNDS; round++) {
  for (const { policy, rtt } of order(CELLS, round)) {
    const site = sites[policy];
    const relayLog = path.join(T, `relay-${policy}-${rtt}-${round}.log`);
    const relay = start("python3", ["lab/scripts/link_impair.py", "--self-timing", "--udp", `${UDP_IN}:${SRV}`,
      "--tcp", `${TCP_IN}:${site.port}`, "--delay-ms", String(rtt / 2)], fs.openSync(relayLog, "a"));
    await new Promise((r) => setTimeout(r, 1000));
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), "policy-profile-"));
    const ctx = await chromium.launchPersistentContext(dir, { headless: true, args: ["--disable-background-networking"] });
    const opens = [];
    try {
      opens.push({ profile: "cold", ...(await open(ctx, site)) });
      opens.push({ profile: "warm", ...(await open(ctx, site)) });
      deploy(site, 2);
      opens.push({ profile: "after a deploy", ...(await open(ctx, site)) });
    } catch (e) {
      process.stderr.write(`${policy} ${rtt} ms round ${round}: ${e.message}\n`);
    }
    deploy(site, 1);
    await ctx.close();
    fs.rmSync(dir, { recursive: true, force: true });
    await new Promise((r) => (relay.exitCode != null ? r() : (relay.once("exit", r), relay.kill())));
    if (fs.readFileSync(relayLog, "utf8").includes("VOID")) {
      voided++;
      process.stderr.write(`${policy} ${rtt} ms round ${round}: VOID, the relay was late\n`);
    } else rows.push(...opens.map((o) => ({ round, rtt, policy, ...o })));
  }
}
if (process.env.ROWS) fs.writeFileSync(process.env.ROWS, rows.map((r) => JSON.stringify(r)).join("\n") + "\n");

const median = (a) => a.slice().sort((x, y) => x - y)[a.length >> 1];
console.log(`${rows.length} opens, ${voided} cells void; medians`);
console.log("rtt  policy    open            requests code 304s  bytes     code bytes  first picture ms");
for (const rtt of RTTS) for (const policy of POLICIES) for (const profile of ["cold", "warm", "after a deploy"]) {
  const rs = rows.filter((r) => r.rtt === rtt && r.policy === policy && r.profile === profile);
  if (!rs.length) continue;
  const m = (k) => median(rs.map((r) => r[k]));
  console.log(`${String(rtt).padEnd(4)} ${policy.padEnd(9)} ${profile.padEnd(15)} ${String(m("requests")).padStart(8)} ${String(m("code")).padStart(4)} ` +
    `${String(m("notModified")).padStart(4)} ${String(m("bytes")).padStart(9)} ${String(m("codeBytes")).padStart(11)} ${String(m("firstPicture")).padStart(8)}  (n=${rs.length})`);
}
process.exit(0);
