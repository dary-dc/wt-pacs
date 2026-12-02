/**
 * FIT-SWITCH-FIX's default-delivery cell: the parent's page (A, and A2 for the noise floor) against the branch's (B), each
 * served by its own tree's dev-server, the same series servers behind them, interleaved in a Williams order, each load a
 * fresh context on a 1080 × 2100 canvas over loopback; from navigation, the first view frame labelled and the fill on the status line, and the page's own fill.
 *
 *   NODE_PATH=$(npm root -g) node ab.mjs PARENT BRANCH DIR SET OUT.jsonl ROUNDS     DIR holds SET.sbnd, SET-q8-g8.sbnd and their metadata
 */
import { execFileSync, spawn } from "node:child_process";
import { createSocket } from "node:dgram";
import { appendFileSync, mkdtempSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";

const [PARENT, BRANCH, DIR, SET, OUT, ROUNDS] = process.argv.slice(2);
const T = mkdtempSync(path.join(tmpdir(), "ab-"));
const children = [];
process.on("exit", () => { for (const c of children) c.kill("SIGKILL"); });
const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  child.stdout.on("data", (d) => { out += d; const m = re.exec(out); if (m) resolve(m); });
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out.slice(-300)}`)));
});
const run = (cmd, args) => { const c = spawn(cmd, args, { stdio: ["ignore", "pipe", "inherit"] }); children.push(c); return c; };
async function udpPort() {
  const s = createSocket("udp4");
  await new Promise((r) => s.bind(0, "127.0.0.1", r));
  const { port } = s.address();
  await new Promise((r) => s.close(r));
  return port;
}
const [key, cert] = [`${T}/key.pem`, `${T}/cert.pem`];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]) }).toString().split(" ")[0];
const view = `${SET}-q8-g8`;
for (const id of [view, SET]) {
  const port = await udpPort();
  await started(run(path.join(BRANCH, "target/release/series-server"), ["--port", String(port), "--bind", "127.0.0.1", "--series", `${DIR}/${id}.sbnd`, "--cert-pem", cert, "--key-pem", key]), /transport=/);
  writeFileSync(`${T}/${id}.json`, JSON.stringify({ wt_url: `https://127.0.0.1:${port}/`, cert_sha256: hash, client: "ts" }));
}
const host = async (root) => {
  const [, port] = await started(run("python3", [path.join(root, "server/dev-server.py"), "--port", "0", "--metadata", `${DIR}/${view}.metadata.json`, "--transport", `${T}/${view}.json`,
    "--exact-metadata", `${DIR}/${SET}.metadata.json`, "--exact-transport", `${T}/${SET}.json`]), /port=(\d+)/);
  return `http://127.0.0.1:${port}/`;
};
const url = { A: await host(PARENT), A2: await host(PARENT), B: await host(BRANCH) };
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
async function load(arm) {
  const context = await browser.newContext({ viewport: { width: 1080, height: 2100 }, deviceScaleFactor: 1 });
  const tab = await context.newPage();
  await tab.addInitScript(() => {
    globalThis.__seen = {};
    new MutationObserver(() => {
      if (document.getElementById("quality")?.hidden === false) __seen.first ??= performance.now();
      if (/fill \d+ ms/.test(document.getElementById("status")?.textContent ?? "")) __seen.fill ??= performance.now();
    }).observe(document, { childList: true, characterData: true, subtree: true, attributes: true });
  });
  await tab.goto(url[arm]);
  await tab.waitForFunction(() => /fill \d+ ms|error/.test(document.getElementById("status").textContent), null, { timeout: 180_000 }).catch(() => {});
  const status = await tab.textContent("#status");
  const seen = await tab.evaluate(() => __seen);
  await context.close();
  const num = (re) => Number(re.exec(status)?.[1] ?? NaN);
  return { navFirstMs: seen.first ?? null, navFillMs: seen.fill ?? null, fillMs: num(/fill (\d+) ms/), received: num(/received (\d+)/), status: /error/.test(status) ? status : undefined };
}
const ORDERS = [["A", "A2", "B"], ["A2", "B", "A"], ["B", "A", "A2"], ["A", "B", "A2"], ["B", "A2", "A"], ["A2", "A", "B"]];
for (let r = 0; r < Number(ROUNDS); r++) {
  for (const arm of ORDERS[r % ORDERS.length]) {
    const row = { at: new Date().toISOString(), set: SET, delivery: "view", round: r, arm, ...(await load(arm)) };
    appendFileSync(OUT, JSON.stringify(row) + "\n");
    console.log(`r${r} ${arm}: nav first ${Math.round(row.navFirstMs)} fill ${Math.round(row.navFillMs)} (page fill ${row.fillMs}) received ${row.received}${row.status ? ` ${row.status}` : ""}`);
  }
}
await browser.close();
process.exit(0);
