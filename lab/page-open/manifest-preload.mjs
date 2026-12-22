/**
 * A direct open of an AV1 view's dialling link: today's index.html against one that preloads the decoder manifest, on the
 * deploy's nginx template (TLS, HTTP/2) and one `--root` server, a study of two series (an AV1 view and its exact series)
 * from a synthetic set through the product's ingest, both planes through lab/scripts/link_impair.py. Each visit is a fresh
 * profile: the lab hook's modules fetched from a page that loads no code, the link opened (`cold`), then again (`second`).
 * Pre-registered in docs/client/evidence/manifest-preload.md §3.
 *
 *   BUILD=... NODE_PATH=$(npm root -g) node lab/page-open/manifest-preload.mjs ROUNDS
 *
 * RTTS=40,80,160; RELAY_CPU=N, each relay alone on core N; ROWS=FILE keeps every visit; MUTANT=1 serves the preload
 * without `crossorigin`, which fetch() cannot use; AA=1 serves both arms today's page, which must tie. PYTHON names an interpreter with ingest/requirements.txt.
 */
import { execFileSync, spawn } from "node:child_process";
import fs from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { order } from "../order.mjs";

const { chromium } = createRequire(import.meta.url)("playwright");
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const ROUNDS = Number(process.argv[2] || 3);
const RTTS = (process.env.RTTS || "40,80,160").split(",").map(Number);
const BUILD = process.env.BUILD || path.join(ROOT, "ingest/.build");
const PYTHON = process.env.PYTHON || "python3";
const ARMS = ["today", "preload"];
const T = fs.mkdtempSync(path.join(os.tmpdir(), "manifest-preload-"));
const kids = [];
const start = (cmd, args, log) => {
  const p = spawn(cmd, args, { cwd: ROOT, stdio: ["ignore", log, log] });
  kids.push(p);
  return p;
};
process.on("exit", () => {
  for (const p of kids) p.kill();
  fs.rmSync(T, { recursive: true, force: true });
});
const port = () => 30000 + ((Math.random() * 20000) | 0);
const [UDP_SRV, UDP_IN, TCP_IN] = [port(), port(), port()];
const TCP_SRV = { today: port(), preload: port() };

// The study: a synthetic 12-bit set, 24 frames of 512×512, as its exact series and its AV1 view at Q 8 in groups of 8.
const set = path.join(T, "set");
execFileSync(PYTHON, ["-I", "-c", `
import numpy as np, hashlib, json, pathlib, sys
d = pathlib.Path(sys.argv[1]); d.mkdir(); n, w, h = 24, 512, 512
rng = np.random.default_rng(7); y, x = np.mgrid[0:h, 0:w]
for i in range(n):
    f = (1800 + 900 * np.sin(x / 37 + i / 5) * np.cos(y / 53 - i / 7) + rng.normal(0, 40, (h, w))).clip(0, 4095).astype('<u2')
    (d / f'{i:03d}.raw').write_bytes(f.tobytes())
    (d / f'{i:03d}.sha256').write_text(hashlib.sha256(f.tobytes()).hexdigest() + '\\n')
json.dump(dict(frameCount=n, width=w, height=h, channels=1, bitsStored=12, signed=False, min=0, max=4095, photometric='MONOCHROME2',
  modality='MG', window=dict(center=[2048], width=[4096], function='LINEAR')), open(d / 'metadata.json', 'w'))
`, set]);
execFileSync("cargo", ["build", "-q", "--release", "-p", "series-server", "-p", "pack-series"], { cwd: ROOT });
const BIN = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release");
const studies = path.join(T, "studies");
fs.mkdirSync(studies);
for (const [id, args] of [["s1", ["--codec", "htj2k"]], ["s1-q8-g8", ["--lossy", "8", "8", "--exact-series", "s1"]]]) {
  execFileSync(PYTHON, [path.join(ROOT, "lab/av1/tools/ingest_coded.py"), BUILD, set, path.join(T, id), ...args], { cwd: ROOT, stdio: "ignore" });
  fs.copyFileSync(path.join(T, id, "metadata.json"), path.join(studies, `${id}.metadata.json`));
  execFileSync(path.join(BIN, "pack-series"), ["--metadata", path.join(studies, `${id}.metadata.json`), "--frames", path.join(T, id),
    "--output", path.join(studies, `${id}.sbnd`)], { stdio: "ignore" });
}

execFileSync("bash", ["-c", `openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -keyout ${T}/key.pem -out ${T}/cert.pem \
  -days 2 -nodes -subj /CN=localhost -addext basicConstraints=critical,CA:FALSE -addext keyUsage=critical,digitalSignature \
  -addext extendedKeyUsage=serverAuth -addext subjectAltName=DNS:localhost,IP:127.0.0.1 2>/dev/null \
  && mkdir -p ${T}/home/.pki/nssdb && certutil -N -d sql:${T}/home/.pki/nssdb --empty-password \
  && certutil -A -d sql:${T}/home/.pki/nssdb -n page -t P,, -i ${T}/cert.pem`]);
const spki = execFileSync("bash", ["-c", `openssl x509 -in ${T}/cert.pem -pubkey -noout | openssl pkey -pubin -outform DER \
  | openssl dgst -sha256 -binary | base64`]).toString().trim();
const out = path.join(T, "out");
execFileSync("sh", [path.join(ROOT, "scripts/series-root.sh"), studies, out, `https://127.0.0.1:${UDP_IN}/`, ""]);
fs.copyFileSync(path.join(out, "s1-q8-g8/dev-transport.json"), path.join(out, "dev-transport.json"));
start(path.join(BIN, "series-server"), ["--port", String(UDP_SRV), "--root", path.join(out, "root"), "--cert-pem", `${T}/cert.pem`,
  "--key-pem", `${T}/key.pem`], fs.openSync(path.join(T, "server.log"), "a"));

const collected = { on: () => {} };
const collector = createServer((req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    if (req.url === "/result") collected.on(JSON.parse(body));
    res.writeHead(200, { "Access-Control-Allow-Origin": "*" }).end();
  });
});
await new Promise((r) => collector.listen(0, "127.0.0.1", r));
const POST = `http://127.0.0.1:${collector.address().port}/`;

// Each arm its own copy of client/, aged, as every file a visit fetches must be (README §); they differ in index.html's preload alone.
const PRELOAD = process.env.AA ? "" : `<link rel="preload" href="/client/decode/wasm/build/manifest.sha256" as="fetch"${process.env.MUTANT ? "" : " crossorigin"}>`;
for (const arm of ARMS) {
  const site = path.join(T, `site-${arm}`);
  fs.mkdirSync(site);
  fs.cpSync(path.join(ROOT, "client"), path.join(site, "client"), { recursive: true, dereference: true });
  for (const d of ["lab/viewer", "lab/frame-clock"]) fs.cpSync(path.join(ROOT, d), path.join(site, d), { recursive: true, dereference: true });
  fs.symlinkSync(out, path.join(site, "wt"));
  const html = path.join(site, "client/viewer/index.html");
  const page = fs.readFileSync(html, "utf8").split("\n").filter((l) => !l.includes("manifest.sha256")).join("\n");
  const after = '<link rel="modulepreload" href="/client/viewer/viewer.js">';
  if (!page.includes(after)) throw new Error("index.html preloads no viewer.js");
  fs.writeFileSync(html, arm === "preload" ? page.replace(after, `${after}\n${PRELOAD}`) : page);
  execFileSync("bash", ["-c", `find ${site}/client ${site}/lab -exec touch -h -d '-2 hours' {} +`]);
}
// The template's maps once, its server block once an arm.
const template = fs.readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8")
  .replace("${TLS_LISTEN}", "").replace("${VISIT_REPORT}", "")
  .replace("${WT_ORIGINS}", `https://127.0.0.1:${UDP_IN} ${POST.slice(0, -1)}`)
  .replace(/\$\{SERIES\}/g, "s1-q8-g8").replace(/\$\{EXACT_SERIES\}/g, "none").replace(/\/studies\//g, `${studies}/`)
  .replace("location /client/ { try_files $uri =404; }", "location /client/ { try_files $uri =404; }\n    location /lab/ { try_files $uri =404; }");
const serverAt = template.indexOf("server {");
const servers = ARMS.map((arm) => template.slice(serverAt).replace(/\/srv\/wt-pacs/g, path.join(T, `site-${arm}`))
  .replace(/listen\s+8765;/, `listen 127.0.0.1:${TCP_SRV[arm]} ssl http2;\n    ssl_certificate ${T}/cert.pem;\n    ssl_certificate_key ${T}/key.pem;`));
fs.writeFileSync(path.join(T, "site.conf"), template.slice(0, serverAt) + servers.join("\n"));
fs.mkdirSync(path.join(T, "ngx"));
fs.writeFileSync(path.join(T, "nginx.conf"), `${process.getuid() === 0 ? "user root;\n" : ""}pid ${T}/nginx.pid;\nerror_log ${T}/nginx-error.log error;\nevents {}\nhttp {\n  access_log off;\n` +
  ["client_body", "proxy", "fastcgi", "uwsgi", "scgi"].map((d) => `  ${d}_temp_path ${T}/ngx;\n`).join("") + `  include ${T}/site.conf;\n}\n`);
start("nginx", ["-c", path.join(T, "nginx.conf"), "-g", "daemon off;"], fs.openSync(path.join(T, "nginx.log"), "a"));
await new Promise((r) => setTimeout(r, 1500));

/** A relay for both planes per visit, its TCP side to the arm's host; a visit it was late for is VOID (docs/rig-limits.md §6). */
async function relayUp(arm, rtt, tag) {
  const log = path.join(T, `relay-${tag}.log`);
  const rt = ["chrt", "-f", "50", "python3", "lab/scripts/link_impair.py", "--self-timing", "--udp", `${UDP_IN}:${UDP_SRV}`,
    "--tcp", `${TCP_IN}:${TCP_SRV[arm]}`, "--delay-ms", String(rtt / 2), "--rate-kbit", "100000", "--queue-pkts", "1000"];
  const [cmd, ...rest] = process.env.RELAY_CPU ? ["taskset", "-c", process.env.RELAY_CPU, ...rt] : rt;
  const p = start(cmd, rest, fs.openSync(log, "a"));
  await new Promise((r) => setTimeout(r, 1000));
  return async () => {
    await new Promise((r) => (p.exitCode != null ? r() : (p.once("exit", r), p.kill())));
    return fs.readFileSync(log, "utf8").includes("VOID");
  };
}

const BASE = `https://127.0.0.1:${TCP_IN}`;
const LAB = { opts: JSON.stringify({ cache: false }), post: POST, origin: "navigation" };
// The lab hook's modules and what they import, fetched before the cold open in both arms so that the hook adds no round trip to either;
// seven are the client's, so the module graph's second level is warm and the cold open's saving is the manifest's alone.
const HOOK = ["/lab/viewer/levers.js", "/lab/viewer/hooks.js", "/lab/viewer/trace.js", "/lab/viewer/check-page.js", "/lab/viewer/check-view.js",
  "/lab/frame-clock/busy.js", "/lab/frame-clock/phase.js", "/lab/paint-settle/fence.js", "/client/view/controller.js", "/client/view/store.js", "/client/view/clock.js",
  "/client/decode/depth-cut.js", "/client/decode/wasm-glue.js", "/client/paint/reference.js", "/client/paint/voi.js"];

/** The AV1 view's dialling link as the list writes it, read once from the list in a profile of its own. */
async function dialling() {
  const relayDown = await relayUp("today", 40, "link");
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "manifest-preload-p-"));
  const ctx = await chromium.launchPersistentContext(dir, { headless: true, executablePath: process.env.CHROME_PATH || chromium.executablePath(),
    args: [`--ignore-certificate-errors-spki-list=${spki}`, `--origin-to-force-quic-on=127.0.0.1:${UDP_IN}`], env: { ...process.env, HOME: `${T}/home` } });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/`);
  const u = new URL(await page.locator("#series a", { hasText: "AV1 view" }).first().getAttribute("href"), BASE);
  await ctx.close();
  fs.rmSync(dir, { recursive: true, force: true });
  await relayDown();
  if (!u.searchParams.has("port")) throw new Error("the list wrote no dialling link");
  for (const [k, v] of Object.entries(LAB)) u.searchParams.set(k, v);
  return u.href;
}
const LINK = await dialling();
console.log(`the dialling link: ${LINK.split("&opts=")[0]}`);

/** The link opened directly; the page's report, and whether the page's fetch took the manifest from the preload. */
async function open(page) {
  const posted = new Promise((resolve, reject) => {
    collected.on = resolve;
    setTimeout(() => reject(new Error("no report in 60 s")), 60000);
  });
  await page.goto(LINK);
  const r = await posted;
  if (r.error || r.failures.length) throw new Error(r.error ?? r.failures[0].reason);
  const manifests = await page.evaluate(() => performance.getEntriesByType("resource").filter((e) => e.name.endsWith("/manifest.sha256")).length);
  const frame0 = r.frames.find((f) => f.i === 0);
  return { connect: r.boot.connect - r.issuedAt, lastByte: frame0.lastByte - r.issuedAt, shown: frame0.painted - r.issuedAt, manifests };
}

const rows = [];
let voided = 0;
let failed = 0;
for (const rtt of RTTS) {
  for (let round = 0; round < ROUNDS; round++) {
    let prev = null;
    for (const arm of order(ARMS, round)) {
      const relayDown = await relayUp(arm, rtt, `${arm}-${rtt}-${round}`);
      const dir = fs.mkdtempSync(path.join(os.tmpdir(), "manifest-preload-p-"));
      const ctx = await chromium.launchPersistentContext(dir, {
        headless: true, executablePath: process.env.CHROME_PATH || chromium.executablePath(),
        args: ["--disable-background-networking", `--ignore-certificate-errors-spki-list=${spki}`, `--origin-to-force-quic-on=127.0.0.1:${UDP_IN}`],
        env: { ...process.env, HOME: `${T}/home` },
      });
      const got = [];
      try {
        const page = await ctx.newPage();
        await page.goto(`${BASE}/no-code-here`);
        await page.evaluate((hook) => Promise.all(hook.map((u) => fetch(u).then((r) => r.arrayBuffer()))), HOOK);
        got.push({ visit: "cold", ...(await open(page)) });
        got.push({ visit: "second", ...(await open(page)) });
      } catch (e) {
        failed++;
        process.stderr.write(`rtt=${rtt} ${arm} round ${round}: ${e.message.split("\n")[0]}\n`);
      }
      await ctx.close();
      fs.rmSync(dir, { recursive: true, force: true });
      if (await relayDown()) {
        voided++;
        process.stderr.write(`rtt=${rtt} ${arm} round ${round}: VOID, the relay was late\n`);
      } else for (const g of got) rows.push({ rtt, round, arm, prev, ...g });
      prev = arm;
    }
    if (process.env.ROWS) fs.writeFileSync(process.env.ROWS, rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
  }
}

const median = (a) => a.slice().sort((x, y) => x - y)[a.length >> 1];
/** The least-squares slope of the per-delay medians against the round trip: the serial round trips spent. */
function slope(of, key) {
  const pts = RTTS.map((rtt) => [rtt, median(of.filter((r) => r.rtt === rtt).map((r) => r[key]))]).filter(([, y]) => y !== undefined);
  const mx = pts.reduce((s, [x]) => s + x, 0) / pts.length;
  const my = pts.reduce((s, [, y]) => s + y, 0) / pts.length;
  return pts.reduce((s, [x, y]) => s + (x - mx) * (y - my), 0) / pts.reduce((s, [x]) => s + (x - mx) ** 2, 0);
}
console.log(`${process.env.AA ? "A/A (both arms today's page) " : process.env.MUTANT ? "MUTANT (the preload without crossorigin) " : ""}rounds ${ROUNDS}, rtts ${RTTS}, ${voided} visits VOID, ${failed} failed`);
for (const visit of ["cold", "second"]) {
  const of = (arm) => rows.filter((r) => r.visit === visit && r.arm === arm);
  console.log(`${visit} visit: manifest entries a page, median today ${median(of("today").map((r) => r.manifests))}, preload ${median(of("preload").map((r) => r.manifests))}`);
  for (const key of ["connect", "lastByte", "shown"]) {
    const [a, b] = ARMS.map((arm) => slope(of(arm), key));
    console.log(`  ${key}: slope today ${a.toFixed(2)} rt, preload ${b.toFixed(2)} rt, saving ${(a - b).toFixed(2)} rt`);
    for (const rtt of RTTS) {
      const paired = [];
      for (let round = 0; round < ROUNDS; round++) {
        const [t, p] = ARMS.map((arm) => of(arm).find((x) => x.rtt === rtt && x.round === round));
        if (t && p) paired.push(t[key] - p[key]);
      }
      console.log(`    ${rtt} ms: today − preload median ${paired.length ? median(paired).toFixed(1) : "—"} ms, preload earlier in ${paired.filter((x) => x > 0).length} of ${paired.length} paired rounds`);
    }
  }
}
process.exit(0);
