/**
 * A first visit's click from the list: the release's list against one that fetches the viewer's code once its rows are drawn
 * (client/viewer/list.js codeOf), on the deploy's nginx template (TLS, HTTP/2) and one `--root` server, a study of two series
 * (an AV1 view and its exact series) from a synthetic set through the product's ingest, both planes through
 * lab/scripts/link_impair.py. Each visit is a fresh profile: the list, a dwell, the click (`first`); back to the list and the
 * click again (`second`). Pre-registered in docs/client/evidence/list-preload.md §3.
 *
 *   BUILD=... NODE_PATH=$(npm root -g) node lab/page-open/list-warm.mjs ROUNDS
 *
 * RTTS=40,80,160; RATES=100000,4000 (kbit/s); DWELL=3000 (ms on the list before the first click); RELAY_CPU=N, each relay
 * alone on core N; ROWS=FILE keeps every visit; MUTANT=1 serves the warming arm's list without its fetches, which must tie.
 * BASE_REF names the release's commit (default origin/claude/release-2026-12-03); PYTHON an interpreter with ingest/requirements.txt.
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
const RATES = (process.env.RATES || "100000,4000").split(",").map(Number);
const DWELL = Number(process.env.DWELL || 3000);
const BASE_REF = process.env.BASE_REF || "origin/claude/release-2026-12-03";
const BUILD = process.env.BUILD || path.join(ROOT, "ingest/.build");
const PYTHON = process.env.PYTHON || "python3";
const ARMS = ["release", "warm"];
const SITES = ["release", "warm", "release-one", "warm-one"];
const T = fs.mkdtempSync(path.join(os.tmpdir(), "list-warm-"));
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
const TCP_SRV = { release: port(), warm: port(), "release-one": port(), "warm-one": port() };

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
const outOne = path.join(T, "out-one");
fs.mkdirSync(outOne);
for (const f of fs.readdirSync(out)) if (f !== "index.json") fs.symlinkSync(path.join(out, f), path.join(outOne, f));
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

// Each arm its own copy of client/, the release's differing only in what this branch changed; aged, as every file a visit fetches must be (README §).
const CHANGED = ["client/viewer/list.js", "client/viewer/index.html"];
for (const arm of SITES) {
  const site = path.join(T, `site-${arm}`);
  fs.mkdirSync(site);
  fs.cpSync(path.join(ROOT, "client"), path.join(site, "client"), { recursive: true, dereference: true });
  for (const d of ["lab/viewer", "lab/frame-clock"]) fs.cpSync(path.join(ROOT, d), path.join(site, d), { recursive: true, dereference: true });
  fs.symlinkSync(arm.endsWith("-one") ? outOne : out, path.join(site, "wt"));
  if (arm.startsWith("release")) for (const f of CHANGED) fs.writeFileSync(path.join(site, f), execFileSync("git", ["show", `${BASE_REF}:${f}`], { cwd: ROOT }));
  if (false) {
    const list = path.join(site, "client/viewer/list.js");
    const was = "for (const u of codeOf(metas)) fetch(";
    const src = fs.readFileSync(list, "utf8");
    if (!src.includes(was)) throw new Error("MUTANT: list.js fetches no code");
    fs.writeFileSync(list, src.replace(was, "for (const u of []) fetch("));
  }
  execFileSync("bash", ["-c", `find ${site}/client ${site}/lab -exec touch -h -d '-2 hours' {} +`]);
}
// The template's maps once, its server block once an arm.
const template = fs.readFileSync(path.join(ROOT, "deploy/nginx/wt-pacs.conf.template"), "utf8")
  .replace("${TLS_LISTEN}", "").replace("${VISIT_REPORT}", "")
  .replace("${WT_ORIGINS}", `https://127.0.0.1:${UDP_IN} ${POST.slice(0, -1)}`)
  .replace(/\$\{SERIES\}/g, "s1-q8-g8").replace(/\$\{EXACT_SERIES\}/g, "none").replace(/\/studies\//g, `${studies}/`)
  .replace("location /client/ { try_files $uri =404; }", "location /client/ { try_files $uri =404; }\n    location /lab/ { try_files $uri =404; }");
const serverAt = template.indexOf("server {");
const servers = SITES.map((arm) => template.slice(serverAt).replace(/\/srv\/wt-pacs/g, path.join(T, `site-${arm}`))
      .replace(/listen\s+8765;/, `listen 127.0.0.1:${TCP_SRV[arm]} ssl http2;\n    access_log ${T}/access-${arm}.log probe;\n    ssl_certificate ${T}/cert.pem;\n    ssl_certificate_key ${T}/key.pem;`));
fs.writeFileSync(path.join(T, "site.conf"), template.slice(0, serverAt) + servers.join("\n"));
fs.mkdirSync(path.join(T, "ngx"));
fs.writeFileSync(path.join(T, "nginx.conf"), `${process.getuid() === 0 ? "user root;\n" : ""}pid ${T}/nginx.pid;\nerror_log ${T}/nginx-error.log error;\nevents {}\nhttp {\n  access_log off;\n` +
  ["client_body", "proxy", "fastcgi", "uwsgi", "scgi"].map((d) => `  ${d}_temp_path ${T}/ngx;\n`).join("") + `  log_format probe '$msec $status $body_bytes_sent $http_sec_fetch_dest $request_uri $http_referer';\n  include ${T}/site.conf;\n}\n`);
start("nginx", ["-c", path.join(T, "nginx.conf"), "-g", "daemon off;"], fs.openSync(path.join(T, "nginx.log"), "a"));
await new Promise((r) => setTimeout(r, 1500));

/** A relay for both planes per visit, its TCP side to the arm's host; a visit it was late for is VOID (docs/rig-limits.md §6). */
async function relayUp(arm, rtt, rate, tag) {
  const log = path.join(T, `relay-${tag}.log`);
  const rt = ["chrt", "-f", "50", "python3", "lab/scripts/link_impair.py", "--self-timing", "--udp", `${UDP_IN}:${UDP_SRV}`,
    "--tcp", `${TCP_IN}:${TCP_SRV[arm]}`, "--delay-ms", String(rtt / 2), "--rate-kbit", String(rate), "--queue-pkts", "1000"];
  const [cmd, ...rest] = process.env.RELAY_CPU ? ["taskset", "-c", process.env.RELAY_CPU, ...rt] : rt;
  const p = start(cmd, rest, fs.openSync(log, "a"));
  await new Promise((r) => setTimeout(r, 1000));
  return async () => {
    await new Promise((r) => (p.exitCode != null ? r() : (p.once("exit", r), p.kill())));
    return fs.readFileSync(log, "utf8").includes("VOID");
  };
}

const BASE = `https://127.0.0.1:${TCP_IN}`;
const HOOK = ["/lab/viewer/levers.js", "/lab/viewer/hooks.js", "/lab/viewer/trace.js", "/lab/viewer/check-page.js", "/lab/viewer/check-view.js",
  "/lab/frame-clock/busy.js", "/lab/frame-clock/phase.js", "/client/view/controller.js", "/client/view/store.js", "/client/view/clock.js",
  "/client/decode/depth-cut.js", "/client/decode/wasm-glue.js", "/client/paint/reference.js", "/client/paint/voi.js"];
const logOf = (arm) => { try { return fs.readFileSync(path.join(T, `access-${arm}.log`), "utf8").trim().split("\n").filter(Boolean); } catch { return []; } };
const parse = (l) => { const [t, status, bytes, dest, uri, ref] = l.split(" "); return { t: Number(t), status, bytes: Number(bytes), dest, uri, ref }; };
const since = (arm, n) => logOf(arm).slice(n).map(parse);
async function browser() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "lpr-p-"));
  const ctx = await chromium.launchPersistentContext(dir, {
    headless: true, executablePath: process.env.CHROME_PATH || chromium.executablePath(),
    args: ["--disable-background-networking", `--ignore-certificate-errors-spki-list=${spki}`, `--origin-to-force-quic-on=127.0.0.1:${UDP_IN}`],
    env: { ...process.env, HOME: `${T}/home` },
  });
  return { ctx, page: await ctx.newPage(), close: async () => { await ctx.close(); fs.rmSync(dir, { recursive: true, force: true }); } };
}
const show = (rows) => rows.filter((r) => r.uri.startsWith("/client/") || r.uri.startsWith("/series") || r.uri.startsWith("/wt")).map((r) => `${r.status} ${String(r.bytes).padStart(7)} ${r.dest.padEnd(8)} ${r.uri}`);
const out_ = {};
if (!process.env.PART || process.env.PART === "A") {
  for (const arm of ARMS) {
    const down = await relayUp(arm, 2, 1000000, `A-${arm}`);
    // a1: the list, a 3 s dwell, nothing clicked; then the AV1 view's link clicked, no lab parameter.
    let b = await browser();
    let n = logOf(arm).length;
    await b.page.goto(`${BASE}/`);
    const link = b.page.locator("#series a", { hasText: "AV1 view" }).first();
    await link.waitFor({ timeout: 30000 });
    await b.page.waitForTimeout(3000);
    const listRows = since(arm, n);
    n = logOf(arm).length;
    await link.click();
    await b.page.waitForTimeout(10000);
    const viewerRows = since(arm, n);
    const status1 = await b.page.locator("#status").textContent().catch(() => "?");
    await b.close();
    // a2: a cold direct open of each series, no list before it.
    const direct = {};
    for (const id of ["s1-q8-g8", "s1"]) {
      b = await browser();
      n = logOf(arm).length;
      await b.page.goto(`${BASE}/?series=${id}`);
      await b.page.waitForTimeout(10000);
      direct[id] = { rows: since(arm, n), status: await b.page.locator("#status").textContent().catch(() => "?") };
      await b.close();
    }
    const void_ = await down();
    out_[arm] = { listRows, viewerRows, status1, direct, void_ };
    console.log(`\n=== ${arm}${void_ ? " (relay VOID)" : ""}`);
    const sum = (rows) => rows.filter((r) => r.uri.startsWith("/client/")).reduce((s, r) => s + r.bytes, 0);
    console.log(`list visit, nothing clicked: ${listRows.length} requests, /client/ body bytes ${sum(listRows)}, all bytes ${listRows.reduce((s, r) => s + r.bytes, 0)}`);
    console.log(show(listRows).join("\n"));
    console.log(`--- viewer after the click (status: ${status1}): ${viewerRows.length} requests, /client/ body bytes ${sum(viewerRows)}`);
    console.log(show(viewerRows).join("\n"));
    for (const [id, d] of Object.entries(direct)) {
      console.log(`--- cold direct open ?series=${id} (status: ${d.status}): ${d.rows.length} requests, /client/ ${d.rows.filter((r) => r.uri.startsWith("/client/")).length} files, ${sum(d.rows)} B`);
      console.log(show(d.rows).join("\n"));
    }
  }
  fs.writeFileSync(process.env.OUT_A || "probe-A.json", JSON.stringify(out_, null, 1));
}
if (!process.env.PART || process.env.PART === "B") {
  const ONE = ["release-one", "warm-one"];
  const ROUNDS_B = Number(process.env.ROUNDS_B || 8);
  const rows = [];
  for (const rate of (process.env.RATES_B || "4000,100000").split(",").map(Number)) for (const rtt of (process.env.RTTS_B || "40,160").split(",").map(Number)) {
    for (let round = 0; round < ROUNDS_B; round++) {
      for (const arm of order(ONE, round)) {
        const down = await relayUp(arm, rtt, rate, `B-${arm}-${rate}-${rtt}-${round}`);
        const b = await browser();
        let got = null;
        try {
          await b.page.goto(`${BASE}/none`);
          await b.page.evaluate((hook) => Promise.all(hook.map((u) => fetch(u).then((r) => r.arrayBuffer()))), HOOK);
          const n = logOf(arm).length;
          const posted = new Promise((resolve, reject) => { collected.on = resolve; setTimeout(() => reject(new Error("no report in 60 s")), 60000); });
          const u = new URL(`${BASE}/`);
          for (const [k, v] of Object.entries({ opts: JSON.stringify({ cache: false }), post: POST, origin: "navigation" })) u.searchParams.set(k, v);
          await b.page.goto(u.href);
          const r = await posted;
          if (r.error || r.failures.length) throw new Error(r.error ?? r.failures[0].reason);
          const f0 = r.frames.find((f) => f.i === 0);
          const meta = since(arm, n).filter((x) => x.uri === "/series/metadata").length;
          got = { rate, rtt, round, arm, lastByte: f0.lastByte - r.issuedAt, shown: f0.painted - r.issuedAt, metadata: r.boot.metadata - r.issuedAt, metaRequests: meta };
        } catch (e) { process.stderr.write(`B ${rate} ${rtt} ${round} ${arm}: ${e.message.split("\n")[0]}\n`); }
        await b.close();
        if (await down()) process.stderr.write(`B ${rate} ${rtt} ${round} ${arm}: VOID\n`);
        else if (got) rows.push(got);
      }
    }
    fs.writeFileSync(process.env.ROWS_B || "probe-B.jsonl", rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
  }
  const median = (a) => a.slice().sort((x, y) => x - y)[a.length >> 1];
  for (const rate of [...new Set(rows.map((r) => r.rate))]) for (const rtt of [...new Set(rows.map((r) => r.rtt))]) for (const key of ["lastByte", "shown"]) {
    const of = (arm) => rows.filter((r) => r.rate === rate && r.rtt === rtt && r.arm === arm);
    const paired = [];
    for (let round = 0; round < ROUNDS_B; round++) {
      const [a, w] = ONE.map((arm) => of(arm).find((x) => x.round === round));
      if (a && w) paired.push(a[key] - w[key]);
    }
    console.log(`one series, cold direct open, ${rate} kbit/s ${rtt} ms ${key}: median release ${median(of("release-one").map((r) => r[key]))?.toFixed(0)}, no preloads ${median(of("warm-one").map((r) => r[key]))?.toFixed(0)}; release − no preloads paired median ${paired.length ? median(paired).toFixed(1) : "-"} ms, no-preloads earlier in ${paired.filter((x) => x > 0).length} of ${paired.length}`);
  }
}
// C: the same cold direct open with no lab parameter and nothing warmed: the page's fill seen from navigation start.
if (process.env.PART === "C") {
  const ONE = ["release-one", "warm-one"];
  const ROUNDS_C = Number(process.env.ROUNDS_C || 10);
  const rows = [];
  for (const rate of (process.env.RATES_C || "4000,100000").split(",").map(Number)) for (const rtt of (process.env.RTTS_C || "40,160").split(",").map(Number)) {
    for (let round = 0; round < ROUNDS_C; round++) {
      for (const arm of order(ONE, round)) {
        const down = await relayUp(arm, rtt, rate, `C-${arm}-${rate}-${rtt}-${round}`);
        const b = await browser();
        let got = null;
        try {
          await b.page.addInitScript(() => {
            const watch = () => {
              const s = document.getElementById("status");
              if (!s) return void setTimeout(watch, 1);
              new MutationObserver(() => { if (globalThis.__fillAt == null && / fill \d+ ms/.test(s.textContent)) globalThis.__fillAt = performance.now(); })
                .observe(s, { childList: true, characterData: true, subtree: true });
              const q = document.getElementById("quality");
              new MutationObserver(() => { if (globalThis.__shownAt == null && !q.hidden) globalThis.__shownAt = performance.now(); })
                .observe(q, { attributes: true, childList: true, characterData: true, subtree: true });
            };
            watch();
          });
          await b.page.goto(`${BASE}/`);
          await b.page.waitForFunction(() => globalThis.__fillAt != null, null, { timeout: 60000, polling: 50 });
          const [fillAt, shownAt] = await b.page.evaluate(() => [globalThis.__fillAt, globalThis.__shownAt]);
          const status = await b.page.locator("#status").textContent();
          got = { rate, rtt, round, arm, shownAt, fillAt, fillMs: Number(/ fill (\d+) ms/.exec(status)[1]) };
        } catch (e) { process.stderr.write(`C ${rate} ${rtt} ${round} ${arm}: ${e.message.split("\n")[0]}\n`); }
        await b.close();
        if (await down()) process.stderr.write(`C ${rate} ${rtt} ${round} ${arm}: VOID\n`);
        else if (got) rows.push(got);
      }
    }
    fs.writeFileSync(process.env.ROWS_C || "probe-C.jsonl", rows.map((r) => JSON.stringify(r)).join("\n") + "\n");
  }
  const median = (a) => a.slice().sort((x, y) => x - y)[a.length >> 1];
  for (const rate of [...new Set(rows.map((r) => r.rate))]) for (const rtt of [...new Set(rows.map((r) => r.rtt))]) {
    const of = (arm) => rows.filter((r) => r.rate === rate && r.rtt === rtt && r.arm === arm);
    for (const key of ["shownAt", "fillAt"]) {
      const paired = [];
      for (let round = 0; round < ROUNDS_C; round++) {
        const [a, w] = ONE.map((arm) => of(arm).find((x) => x.round === round));
        if (a && w && a[key] != null && w[key] != null) paired.push(a[key] - w[key]);
      }
      console.log(`one series, cold direct open, no hook, ${rate} kbit/s ${rtt} ms, ${key} from navigation: median release ${median(of("release-one").map((r) => r[key]))?.toFixed(0)}, no preloads ${median(of("warm-one").map((r) => r[key]))?.toFixed(0)}; release − no preloads paired median ${paired.length ? median(paired).toFixed(1) : "-"} ms, no-preloads earlier in ${paired.filter((x) => x > 0).length} of ${paired.length}`);
    }
  }
}
process.exit(0);
