/**
 * The click from the list to the first frame: today's link against a dialling link (client/viewer/dial-link.js), on the
 * deploy's nginx template (TLS, HTTP/2) and one `--root` server, a study of two series (an AV1 view and its exact series)
 * from a synthetic set through the product's ingest, both planes through lab/scripts/link_impair.py. Each visit is a fresh
 * profile warmed by one unmeasured open, then the list is opened, its AV1 view's link given the arm's form and clicked.
 * Pre-registered in docs/client/evidence/open-dial-first.md §The cell.
 *
 *   BUILD=... NODE_PATH=$(npm root -g) node lab/page-open/list-click.mjs ROUNDS
 *
 * RTTS=40,80,160; RELAY_CPU=N, each relay alone on core N; RELAY_ARGS="--rate-kbit N …"; ROWS=FILE keeps every visit;
 * MUTANT=1 serves a viewer.js that awaits the metadata before the dialling link's dial, which must lose the saving.
 * PYTHON names an interpreter with ingest/requirements.txt.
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
const RELAY_ARGS = (process.env.RELAY_ARGS || "--rate-kbit 100000 --queue-pkts 1000").split(" ").filter(Boolean);
const BUILD = process.env.BUILD || path.join(ROOT, "ingest/.build");
const PYTHON = process.env.PYTHON || "python3";
const ARMS = ["today", "dialling"];
const FIELDS = ["port", "n", "size", "bits", "lossy", "fp"];
const T = fs.mkdtempSync(path.join(os.tmpdir(), "list-click-"));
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
const [UDP_SRV, UDP_IN, TCP_SRV, TCP_IN] = [port(), port(), port(), port()];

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
// The deploy's layout: no hash in the transport files, so the list writes dialling links (client/viewer/list.js trustedPort).
const out = path.join(T, "out");
execFileSync("sh", [path.join(ROOT, "scripts/series-root.sh"), studies, out, `https://127.0.0.1:${UDP_IN}/`, ""]);
// The host's own transport file, as deploy/server-start.sh copies SERIES's.
fs.copyFileSync(path.join(out, "s1-q8-g8/dev-transport.json"), path.join(out, "dev-transport.json"));
start(path.join(BIN, "series-server"), ["--port", String(UDP_SRV), "--root", path.join(out, "root"), "--cert-pem", `${T}/cert.pem`,
  "--key-pem", `${T}/key.pem`], fs.openSync(path.join(T, "server.log"), "a"));

// The page and the lab hook's report, which the deploy's policy does not name.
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
const site = path.join(T, "site");
fs.mkdirSync(site);
fs.symlinkSync(path.join(ROOT, "lab"), path.join(site, "lab"));
fs.symlinkSync(out, path.join(site, "wt"));
if (process.env.MUTANT) {
  fs.cpSync(path.join(ROOT, "client"), path.join(site, "client"), { recursive: true, dereference: true });
  const viewer = path.join(site, "client/viewer/viewer.js");
  const was = "const dialled = dial && await dialEarly(dial)";
  const src = fs.readFileSync(viewer, "utf8");
  if (!src.includes(was)) throw new Error("MUTANT: viewer.js has no early dial to move");
  fs.writeFileSync(viewer, src.replace(was, "await globalThis.viewerMetadata;\n" + was));
} else fs.symlinkSync(path.join(ROOT, "client"), path.join(site, "client"));
const conf = fs.readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8")
  .replace(/listen\s+8765;/, `listen 127.0.0.1:${TCP_SRV} ssl http2;\n    ssl_certificate ${T}/cert.pem;\n    ssl_certificate_key ${T}/key.pem;`)
  .replace("${TLS_LISTEN}", "").replace("${VISIT_REPORT}", "")
  .replace("${WT_ORIGINS}", `https://127.0.0.1:${UDP_IN} ${POST.slice(0, -1)}`)
  .replace(/\$\{SERIES\}/g, "s1-q8-g8").replace(/\$\{EXACT_SERIES\}/g, "none")
  .replace(/\/studies\//g, `${studies}/`).replace(/\/srv\/wt-pacs/g, site)
  .replace("location /client/ { try_files $uri =404; }", "location /client/ { try_files $uri =404; }\n    location /lab/ { try_files $uri =404; }");
fs.writeFileSync(path.join(T, "site.conf"), conf);
fs.mkdirSync(path.join(T, "ngx"));
// As root, nginx's workers would drop to a user that cannot read this run's private directory.
fs.writeFileSync(path.join(T, "nginx.conf"), `${process.getuid() === 0 ? "user root;\n" : ""}pid ${T}/nginx.pid;\nerror_log ${T}/nginx-error.log error;\nevents {}\nhttp {\n  access_log off;\n` +
  ["client_body", "proxy", "fastcgi", "uwsgi", "scgi"].map((d) => `  ${d}_temp_path ${T}/ngx;\n`).join("") + `  include ${T}/site.conf;\n}\n`);
start("nginx", ["-c", path.join(T, "nginx.conf"), "-g", "daemon off;"], fs.openSync(path.join(T, "nginx.log"), "a"));
await new Promise((r) => setTimeout(r, 1500));

/** A relay for both planes per visit; a visit it was late for is VOID (docs/rig-limits.md §6). */
async function relayUp(rtt, tag) {
  const log = path.join(T, `relay-${tag}.log`);
  const rt = ["chrt", "-f", "50", "python3", "lab/scripts/link_impair.py", "--self-timing", "--udp", `${UDP_IN}:${UDP_SRV}`,
    "--tcp", `${TCP_IN}:${TCP_SRV}`, "--delay-ms", String(rtt / 2), ...RELAY_ARGS];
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

/** Opens the list, gives its AV1 view's link the arm's form and the lab's hook, clicks it, and waits for the page's report. */
async function clickThrough(ctx, arm) {
  const page = await ctx.newPage();
  const asked = [];
  page.on("request", (r) => asked.push(new URL(r.url()).pathname));
  await page.goto(`${BASE}/`);
  const link = page.locator("#series a", { hasText: "AV1 view" }).first();
  await link.waitFor({ timeout: 30000 }).catch(async (e) => {
    throw new Error(`the list shows no AV1 view: ${(await page.locator("body").innerText()).slice(0, 200)}`, { cause: e });
  });
  const href = await link.evaluate((a, [arm, fields, lab]) => {
    const u = new URL(a.href);
    if (arm === "today") for (const k of fields) u.searchParams.delete(k);
    for (const [k, v] of Object.entries(lab)) u.searchParams.set(k, v);
    return (a.href = u.href);
  }, [arm, FIELDS, LAB]);
  if (arm === "dialling" && !new URL(href).searchParams.has("port")) throw new Error("the list wrote no dialling link");
  const posted = new Promise((resolve, reject) => {
    collected.on = resolve;
    setTimeout(() => reject(new Error("no report in 60 s")), 60000);
  });
  await link.click();
  const r = await posted;
  await page.close();
  if (r.error || r.failures.length) throw new Error(r.error ?? r.failures[0].reason);
  const readFile = asked.includes("/wt/s1-q8-g8/dev-transport.json");
  if (readFile !== (arm === "today")) throw new Error(`${arm} ${readFile ? "read" : "never read"} the view's transport file`);
  const frame0 = r.frames.find((f) => f.i === 0);
  return { lastByte: frame0.lastByte - r.issuedAt, shown: frame0.painted - r.issuedAt, metadata: r.boot.metadata - r.issuedAt, connect: r.boot.connect - r.issuedAt };
}

/** Before any round: a dialling link whose numbers are not the series' (a link older than a series written again) is refused by name. */
async function staleLinkRefused() {
  const relayDown = await relayUp(40, "stale");
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "list-click-p-"));
  const ctx = await chromium.launchPersistentContext(dir, { headless: true, executablePath: process.env.CHROME_PATH || chromium.executablePath(),
    args: [`--ignore-certificate-errors-spki-list=${spki}`, `--origin-to-force-quic-on=127.0.0.1:${UDP_IN}`], env: { ...process.env, HOME: `${T}/home` } });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/`);
  const u = new URL(await page.locator("#series a", { hasText: "AV1 view" }).first().getAttribute("href"), BASE);
  u.searchParams.set("n", String(Number(u.searchParams.get("n")) + 1));
  await page.goto(u.href);
  await page.waitForFunction(() => /refused: the link's frameCount 25 is not the metadata's 24/.test(document.getElementById("status").textContent), null, { timeout: 30000 });
  if (await page.locator("#quality").isVisible()) throw new Error("a stale link painted a picture");
  await ctx.close();
  fs.rmSync(dir, { recursive: true, force: true });
  await relayDown();
}
await staleLinkRefused();
console.log("a stale dialling link is refused by name, nothing painted");

const rows = [];
let voided = 0;
let failed = 0;
for (const rtt of RTTS) {
  for (let round = 0; round < ROUNDS; round++) {
    let prev = null;
    for (const arm of order(ARMS, round)) {
      const relayDown = await relayUp(rtt, `${arm}-${rtt}-${round}`);
      const dir = fs.mkdtempSync(path.join(os.tmpdir(), "list-click-p-"));
      const ctx = await chromium.launchPersistentContext(dir, {
        headless: true, executablePath: process.env.CHROME_PATH || chromium.executablePath(),
        args: ["--disable-background-networking", `--ignore-certificate-errors-spki-list=${spki}`, `--origin-to-force-quic-on=127.0.0.1:${UDP_IN}`],
        env: { ...process.env, HOME: `${T}/home` },
      });
      let row = null;
      try {
        await clickThrough(ctx, "today");
        row = { rtt, round, arm, prev, ...(await clickThrough(ctx, arm)) };
      } catch (e) {
        failed++;
        process.stderr.write(`rtt=${rtt} ${arm} round ${round}: ${e.message.split("\n")[0]}\n`);
      }
      await ctx.close();
      fs.rmSync(dir, { recursive: true, force: true });
      if (await relayDown()) {
        voided++;
        process.stderr.write(`rtt=${rtt} ${arm} round ${round}: VOID, the relay was late\n`);
      } else if (row) rows.push(row);
      prev = arm;
    }
  }
}
if (process.env.ROWS) fs.writeFileSync(process.env.ROWS, rows.map((r) => JSON.stringify(r)).join("\n") + "\n");

const median = (a) => a.slice().sort((x, y) => x - y)[a.length >> 1];
/** The least-squares slope of the per-delay medians against the round trip: the serial round trips spent. */
function slope(arm, key) {
  const pts = RTTS.map((rtt) => [rtt, median(rows.filter((r) => r.arm === arm && r.rtt === rtt).map((r) => r[key]))]).filter(([, y]) => y !== undefined);
  const mx = pts.reduce((s, [x]) => s + x, 0) / pts.length;
  const my = pts.reduce((s, [, y]) => s + y, 0) / pts.length;
  return pts.reduce((s, [x, y]) => s + (x - mx) * (y - my), 0) / pts.reduce((s, [x]) => s + (x - mx) ** 2, 0);
}
console.log(`${process.env.MUTANT ? "MUTANT (the dial after the metadata) " : ""}rounds ${ROUNDS}, rtts ${RTTS}, ${voided} visits VOID, ${failed} failed`);
for (const key of ["lastByte", "shown"]) {
  const s = Object.fromEntries(ARMS.map((a) => [a, slope(a, key)]));
  console.log(`${key}: slope today ${s.today.toFixed(2)} rt, dialling ${s.dialling.toFixed(2)} rt, saving ${(s.today - s.dialling).toFixed(2)} rt`);
  for (const rtt of RTTS) {
    const paired = [];
    for (let round = 0; round < ROUNDS; round++) {
      const [t, d] = ARMS.map((a) => rows.find((r) => r.arm === a && r.rtt === rtt && r.round === round));
      if (t && d) paired.push(t[key] - d[key]);
    }
    const earlier = paired.filter((x) => x > 0).length;
    console.log(`  ${rtt} ms: today − dialling median ${paired.length ? median(paired).toFixed(1) : "—"} ms, dialling earlier in ${earlier} of ${paired.length} paired rounds`);
  }
}
process.exit(0);
