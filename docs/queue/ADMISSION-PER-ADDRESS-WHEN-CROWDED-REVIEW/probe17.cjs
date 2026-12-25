// 17 Chromium pages from one loopback address, each holding one WebTransport session, against a series-server binary.
// node probe17.cjs REPO BIN PORT ARM [SERVER_ARGS...]
const { execFileSync, spawn } = require("child_process");
const http = require("http"), fs = require("fs"), os = require("os"), path = require("path");
const [repo, bin, port, arm, ...extra] = process.argv.slice(2);
const T = fs.mkdtempSync(path.join(os.tmpdir(), "p17-"));
const cert = `${T}/cert.pem`, key = `${T}/key.pem`;
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key, "-out", cert,
  "-days", "2", "-nodes", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"], { stdio: "ignore" });
const der = execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]);
const hash = execFileSync("openssl", ["dgst", "-sha256", "-r"], { input: der }).toString().split(" ")[0];
let log = "";
const server = spawn(bin, ["--port", port, "--bind", "127.0.0.1", "--series", `${repo}/fixtures/us_cine_smoke/us_cine_smoke.sbnd`,
  "--cert-pem", cert, "--key-pem", key, ...extra], { stdio: ["ignore", "pipe", "pipe"] });
server.stdout.on("data", (d) => (log += d));
server.stderr.on("data", (d) => (log += d));
const site = http.createServer((_, res) => res.end("<!doctype html><title>page</title>")).listen(0, "127.0.0.1");
(async () => {
  await new Promise((r) => setTimeout(r, 1500));
  const browser = await require("playwright").chromium.launch();
  const rows = [];
  for (let i = 1; i <= 17; i++) {
    const tab = await browser.newPage();
    await tab.goto(`http://127.0.0.1:${site.address().port}/`);
    const result = await tab.evaluate(async ({ port, hash }) => {
      const value = new Uint8Array(hash.match(/../g).map((h) => parseInt(h, 16)));
      window.wt = new WebTransport(`https://127.0.0.1:${port}/`, { serverCertificateHashes: [{ algorithm: "sha-256", value }] });
      const ready = window.wt.ready.then(() => "open", (e) => `refused: ${e.name} source=${e.source}`);
      return Promise.race([ready, new Promise((r) => setTimeout(() => r("no answer in 10 s"), 10000))]);
    }, { port, hash });
    rows.push({ page: i, result });
  }
  const opened = rows.filter((r) => r.result === "open").length;
  console.log(JSON.stringify({ arm, args: extra, chromium: browser.version(), opened, seventeenth: rows[16].result, rows: rows.map((r) => r.result) }));
  console.log("server log, refusals: " + log.split("\n").filter((l) => /refused/.test(l)).map((l) => l.replace(/\x1b\[[0-9;]*m/g, "").trim()).join(" | "));
  await browser.close(); server.kill(); site.close();
})();
