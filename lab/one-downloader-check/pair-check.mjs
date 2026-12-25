// One downloader's page checks on a real pair: docs/client/evidence/exact-frames-as-further-indexes.md §The final check.
// The pair served from one --root server with the WebSocket on, as scripts/series-root.sh lays it; each case opens the
// product's page in headless Chromium, presses Lossless, and fails by name unless the slice is painted exact.
//
//   NODE_PATH=$(npm root -g) node lab/one-downloader-check/pair-check.mjs DIR ID [OLD_SERVER]
//     DIR, ID as scripts/demo-series.sh wrote them; OLD_SERVER a series-server binary of the release, for the older-server case
import { execFileSync, spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const [dir, id, oldServer] = process.argv.slice(2).map((a, k) => (k === 1 ? a : path.resolve(a)));
const meta = JSON.parse(readFileSync(path.join(dir, `${id}.metadata.json`)));
const exact = meta.exactSeries;
const hex = (s) => Buffer.from(s).toString("hex");
const T = mkdtempSync(path.join(tmpdir(), "pair-check-"));
const kids = [];
const stop = (c) => { try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", () => { kids.forEach(stop); rmSync(T, { recursive: true, force: true }); });
const failures = [];
const say = (ok, what) => (ok ? console.log(`  ok  ${what}`) : (failures.push(what), console.log(`  FAIL ${what}`)));
const started = (c, re) => new Promise((ok, no) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) ok(); };
  c.stdout.on("data", read);
  c.stderr.on("data", read);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out.slice(-400)}`)));
});
const run = (cmd, args) => { const c = spawn(cmd, args, { cwd: ROOT, detached: true, stdio: ["ignore", "pipe", "pipe"] }); kids.push(c); return c; };

mkdirSync(`${T}/root/id`, { recursive: true });
for (const s of [id, exact]) symlinkSync(path.join(dir, `${s}.sbnd`), `${T}/root/id/${hex(s)}.sbnd`);
const certPem = path.join(ROOT, "server/dev-cert/cert.pem"), keyPem = path.join(ROOT, "server/dev-cert/key.pem");
const cert = JSON.parse(readFileSync(path.join(ROOT, "client/dev-transport.json"))).cert_sha256;
const spki = execFileSync("bash", ["-c", `openssl x509 -in ${certPem} -pubkey -noout | openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64`]).toString().trim();
const PORT = 4453;
const transport = (s) => ({ wt_url: `https://127.0.0.1:${PORT}/id/${hex(s)}`, ws_url: `wss://127.0.0.1:${PORT}/id/${hex(s)}`, cert_sha256: cert });
writeFileSync(`${T}/view.json`, JSON.stringify(transport(id)));
writeFileSync(`${T}/exact.json`, JSON.stringify(transport(exact)));
const serve = (bin = path.resolve(ROOT, process.env.CARGO_TARGET_DIR || "target", "release/series-server")) =>
  run(bin, ["--port", String(PORT), "--root", `${T}/root`, "--websocket", "--cert-pem", certPem, "--key-pem", keyPem]);
const host = run("python3", ["server/dev-server.py", "--port", "8785", "--metadata", path.join(dir, `${id}.metadata.json`), "--transport", `${T}/view.json`,
  "--exact-metadata", path.join(dir, `${exact}.metadata.json`), "--exact-transport", `${T}/exact.json`]);
let server = serve();
await Promise.all([started(server, /transport=/), started(host, /port=8785/)]);

function watch() {
  globalThis.__events = [];
  const d = Object.getOwnPropertyDescriptor(Worker.prototype, "onmessage");
  Object.defineProperty(Worker.prototype, "onmessage", {
    get() { return d.get.call(this); },
    set(fn) {
      d.set.call(this, fn && function (e) {
        const m = e.data;
        if (m?.kind === "event" && m.type !== "renderer") globalThis.__events.push({ t: performance.now(), type: m.type, i: m.i, exact: m.exact, scope: m.scope, reason: m.reason });
        return fn.call(this, e);
      });
    },
  });
}
const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${spki}`] });

/** The page at `query`: the first picture, then Lossless on slice 0 after `beforePress`; the exact paint or the failure it ends in. */
async function pressed(query, beforePress = async () => {}, waitMs = 60000) {
  const page = await browser.newPage({ viewport: { width: 800, height: 600 } });
  await page.addInitScript(watch);
  await page.goto(`http://127.0.0.1:8785/${query}`);
  const until = (pick, ms) => page.waitForFunction(pick, null, { timeout: ms, polling: 20 }).then((h) => h.jsonValue()).catch(() => null);
  const first = await until(() => globalThis.__events.find((e) => e.type === "shown" && e.i === 0), 60000);
  if (!first) return { error: `no first picture: ${await page.textContent("#status").catch(() => "")}`, page };
  await until(() => !document.getElementById("lossless").hidden, 30000);
  await beforePress(page);
  await page.click("#lossless");
  const end = await until(() => globalThis.__events.find((e) => (e.type === "shown" && e.i === 0 && e.exact === true) || (e.type === "failed" && e.scope === "frame")), waitMs);
  return { end, status: await page.textContent("#status"), page };
}

for (const [name, query] of [["over QUIC", "?preset=on-demand"], ["over the WebSocket", "?preset=on-demand&client=ws"]]) {
  const { end, status, error, page } = await pressed(query);
  say(end?.exact === true, `${name}: slice 0 painted exact on its press (${error ?? JSON.stringify(end)}; ${status})`);
  if (query.includes("ws")) say(/client ws/.test(status ?? ""), `${name}: the page is on the WebSocket (${status})`);
  await page.close();
}

{
  // The exact frame in flight when the server goes: the downloader re-dials the restarted server, naming the exact file
  // again, and the controller's one retry a second later gets it (a lost ask is asked once more: ARCHITECTURE.md).
  let restarted;
  const { end, status, error, page } = await pressed("?preset=on-demand", async (p) => {
    void p.waitForTimeout(30).then(() => {
      stop(server);
      server = serve();
      restarted = started(server, /transport=/);
    });
  });
  await restarted;
  const later = end?.exact ? end : await page.waitForFunction(() => globalThis.__events.find((e) => e.type === "shown" && e.i === 0 && e.exact === true), null, { timeout: 60000, polling: 50 })
    .then((h) => h.jsonValue()).catch(() => null);
  say(later?.exact === true, `a reconnect with a lossless frame owed paints it exact (${error ?? ""}${JSON.stringify(end)}; ${await page.textContent("#status")})`);
  await page.close();
}

if (oldServer) {
  // The release's server reads no `?exact=`: the view is served, and each exact ask is refused by name.
  stop(server);
  server = serve(oldServer);
  await started(server, /transport=/);
  const { end, status, error, page } = await pressed("?preset=on-demand");
  console.log(`  older server: ${error ?? JSON.stringify(end)}; ${status}`);
  say(end?.type === "failed" && /lossless/.test(end.reason ?? ""), "an older server refuses the press by name, the view still shown");
  await page.close();
}

await browser.close();
console.log(failures.length ? `pair check: ${failures.length} failing` : "pair check: each press painted exact, over QUIC, the WebSocket and a reconnect");
process.exit(failures.length ? 1 : 0);
