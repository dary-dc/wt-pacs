// Headless Chromium against series-server with one place per address: what a page past the bound sees. docs/WIRE.md §How many sessions a server admits
// node lab/admission/probe.cjs REPO PORT   (NODE_PATH at the global playwright; REPO/target/debug/series-server built)
const { execFileSync, spawn } = require("child_process");
const http = require("http"), fs = require("fs"), os = require("os"), path = require("path");
const [repo, port] = process.argv.slice(2);
const T = fs.mkdtempSync(path.join(os.tmpdir(), "admission-"));
const cert = `${T}/cert.pem`, key = `${T}/key.pem`;
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const der = execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]);
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: der }).toString().split(" ")[0];
const spki = execFileSync("sh", ["-c", `openssl x509 -in ${cert} -pubkey -noout | openssl pkey -pubin -outform der | openssl dgst -sha256 -binary | base64`]).toString().trim();
let log = "";
const server = spawn(`${repo}/target/debug/series-server`, ["--port", port, "--series", `${repo}/fixtures/us_cine_smoke/us_cine_smoke.sbnd`,
  "--cert-pem", cert, "--key-pem", key, "--websocket", "--max-sessions", "2", "--max-sessions-per-address", "1"], { stdio: ["ignore", "pipe", "pipe"] });
server.stdout.on("data", (d) => (log += d));
server.stderr.on("data", (d) => (log += d));
const page = http.createServer((_, res) => res.end("<!doctype html><title>probe</title>")).listen(8798, "127.0.0.1");
(async () => {
  await new Promise((r) => setTimeout(r, 1500));
  const browser = await require("playwright").chromium.launch({ args: [`--ignore-certificate-errors-spki-list=${spki}`] });
  const tab = await browser.newPage();
  await tab.goto("http://127.0.0.1:8798/");
  const rows = await tab.evaluate(async ({ port, hash }) => {
    const value = new Uint8Array(hash.match(/../g).map((h) => parseInt(h, 16)));
    const dialWt = async () => {
      const t0 = performance.now();
      const wt = new WebTransport(`https://127.0.0.1:${port}/`, { serverCertificateHashes: [{ algorithm: "sha-256", value }] });
      const result = await wt.ready.then(() => "open", (e) => `refused: ${e.name} source=${e.source} "${e.message}"`);
      return { wt, result, ms: Math.round(performance.now() - t0) };
    };
    const dialWs = () => new Promise((resolve) => {
      const t0 = performance.now();
      const ws = new WebSocket(`wss://127.0.0.1:${port}/`);
      ws.onopen = () => { ws.close(); resolve({ result: "open", ms: Math.round(performance.now() - t0) }); };
      ws.onclose = (e) => resolve({ result: `refused: close code ${e.code} "${e.reason}"`, ms: Math.round(performance.now() - t0) });
    });
    const first = await dialWt();
    const second = await dialWt();
    const ws = await dialWs();
    first.wt.close();
    await first.wt.closed.catch(() => {});
    await new Promise((r) => setTimeout(r, 200));
    const third = await dialWt();
    third.wt.close();
    return [["first WebTransport", first], ["second WebTransport", second], ["WebSocket", ws], ["third, after the first closed", third]]
      .map(([what, { result, ms }]) => ({ what, result, ms }));
  }, { port, hash });
  console.log(JSON.stringify({ chromium: browser.version(), rows }, null, 1));
  console.log("server log, refusals:\n" + log.split("\n").filter((l) => /refused/.test(l)).map((l) => l.replace(/\x1b\[[0-9;]*m/g, "")).join("\n"));
  await browser.close(); server.kill(); page.close();
})();
