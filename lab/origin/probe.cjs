// Headless Chromium against series-server: which pages open a session, on both wires. docs/WIRE.md §Which pages may dial
// node lab/origin/probe.cjs REPO PORT [ORIGIN...]   (NODE_PATH at the global playwright; REPO/target/debug/series-server built)
const { execFileSync, spawn } = require("child_process");
const http = require("http"), fs = require("fs"), os = require("os"), path = require("path");
const [repo, port, ...allow] = process.argv.slice(2);
const T = fs.mkdtempSync(path.join(os.tmpdir(), "origin-"));
const cert = `${T}/cert.pem`, key = `${T}/key.pem`;
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const der = execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]);
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: der }).toString().split(" ")[0];
const spki = execFileSync("sh", ["-c", `openssl x509 -in ${cert} -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64`]).toString().trim();
const server = spawn(`${repo}/target/debug/series-server`, ["--port", port, "--series", `${repo}/fixtures/us_cine_smoke/us_cine_smoke.sbnd`,
  "--cert-pem", cert, "--key-pem", key, "--websocket", ...allow.flatMap((o) => ["--allow-origin", o])], { stdio: ["ignore", "pipe", "pipe"] });
server.stdout.on("data", (d) => (log += d));
let log = ""; server.stderr.on("data", (d) => (log += d));
const page = http.createServer((_, res) => res.end("<!doctype html><title>probe</title>")).listen(8799, "127.0.0.1");
(async () => {
  await new Promise((r) => setTimeout(r, 1500));
  const browser = await require("playwright").chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${spki}`] });
  const tab = await browser.newPage();
  const rows = [];
  for (const pageUrl of ["http://127.0.0.1:8799/", "http://localhost:8799/"]) {
    await tab.goto(pageUrl);
    const got = await tab.evaluate(async ({ port, hash }) => {
      const bytes = new Uint8Array(hash.match(/../g).map((h) => parseInt(h, 16)));
      const wt = new WebTransport(`https://127.0.0.1:${port}/`, { serverCertificateHashes: [{ algorithm: "sha-256", value: bytes }] });
      const wtResult = await wt.ready.then(() => "open", (e) => `refused: ${e.name} source=${e.source} "${e.message}"`);
      try { wt.close(); } catch {}
      const wsResult = await new Promise((resolve) => {
        const ws = new WebSocket(`wss://127.0.0.1:${port}/`);
        ws.onopen = () => { ws.close(); resolve("open"); };
        ws.onclose = (e) => resolve(`refused: close code ${e.code} "${e.reason}"`);
      });
      return { origin: location.origin, wt: wtResult, ws: wsResult };
    }, { port, hash });
    rows.push(got);
  }
  console.log(JSON.stringify({ allow, chromium: browser.version(), rows }, null, 1));
  console.log("server log, refusals:\n" + log.split("\n").filter((l) => /refused/.test(l)).map((l) => l.replace(/\x1b\[[0-9;]*m/g, "")).join("\n"));
  await browser.close(); server.kill(); page.close();
})();
