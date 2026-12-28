/**
 * Whether headless Chromium's WebTransport session answers after a silent hold: dial, take frame 0 on the control
 * stream, send nothing for HOLD seconds, ask frame 1; alive means frame 1 arrived. docs/adr/transport-idle-sessions.md.
 *
 *   NODE_PATH=$(npm root -g) node lab/scripts/idle_hold.mjs SERVER_BIN SERIES.sbnd HOLD:FLAGS...
 *   e.g. … 45: 180: '12:--max-idle-timeout-ms 5000'   (one cell per argument, each on its own server)
 */
import { spawn, execFileSync } from "node:child_process";
import { mkdtempSync } from "node:fs";
import { createHash } from "node:crypto";
import http from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createRequire } from "node:module";

const { chromium } = createRequire(import.meta.url)("playwright");
const [bin, series, ...cells] = process.argv.slice(2);

const dir = mkdtempSync(join(tmpdir(), "idle-hold-"));
const [cert, key] = [join(dir, "cert.pem"), join(dir, "key.pem")];
execFileSync("openssl", ["req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-keyout", key,
  "-out", cert, "-days", "10", "-nodes", "-subj", "/CN=localhost"], { stdio: "ignore" });
const der = execFileSync("openssl", ["x509", "-in", cert, "-outform", "DER"]);
const hash = createHash("sha256").update(der).digest("hex");

function serve(flags) {
  const port = 46000 + ((Math.random() * 2000) | 0);
  const args = ["--series", series, "--port", String(port), "--bind", "127.0.0.1", "--cert-pem", cert, "--key-pem", key,
    ...flags];
  const child = spawn(bin, args, { stdio: ["ignore", "ignore", "pipe"] });
  return new Promise((resolve, reject) => {
    child.stderr.on("data", (d) => /listening|serving|bound/i.test(d) && resolve({ child, port, args }));
    child.on("exit", (c) => reject(new Error(`server exited ${c}`)));
    setTimeout(() => resolve({ child, port, args }), 3000);
  });
}

async function hold(page, port, seconds) {
  return page.evaluate(
    async ([url, hex, seconds]) => {
      const t0 = performance.now();
      const at = () => Math.round(performance.now() - t0);
      const wt = new WebTransport(url, {
        serverCertificateHashes: [{ algorithm: "sha-256", value: Uint8Array.from(hex.match(/../g).map((h) => parseInt(h, 16))) }],
      });
      let closedAt = null;
      wt.closed.then(() => (closedAt = at()), () => (closedAt = at()));
      await wt.ready;
      const control = await wt.createBidirectionalStream();
      const writer = control.writable.getWriter();
      const ask = (frame) => {
        const body = new TextEncoder().encode(JSON.stringify({ op: "request_frame", frame }));
        const msg = new Uint8Array(4 + body.length);
        new DataView(msg.buffer).setUint32(0, body.length, true);
        msg.set(body, 4);
        return writer.write(msg);
      };
      const arrived = new Set();
      (async () => {
        const unis = wt.incomingUnidirectionalStreams.getReader();
        for (;;) {
          const { value, done } = await unis.read();
          if (done) return;
          (async () => {
            const r = value.getReader();
            let head = new Uint8Array(0);
            for (;;) {
              const { value: chunk, done: end } = await r.read();
              if (end) return;
              if (head.length < 8) {
                const joined = new Uint8Array(head.length + chunk.length);
                joined.set(head);
                joined.set(chunk, head.length);
                head = joined;
                if (head.length >= 8) arrived.add(new DataView(head.buffer).getUint32(4, false));
              }
            }
          })().catch(() => {});
        }
      })().catch(() => {});
      const until = async (frame, ms) => {
        const end = performance.now() + ms;
        while (!arrived.has(frame) && performance.now() < end) await new Promise((r) => setTimeout(r, 20));
        return arrived.has(frame);
      };
      await ask(0);
      const first = await until(0, 10000);
      const silentFrom = at();
      await new Promise((r) => setTimeout(r, seconds * 1000));
      let asked = true;
      try {
        await Promise.race([ask(1), new Promise((_, no) => setTimeout(() => no(new Error("write stuck")), 5000))]);
      } catch {
        asked = false;
      }
      const alive = asked && (await until(1, 10000));
      return { first, silentFromMs: silentFrom, alive, closedAtMs: closedAt };
    },
    [`https://127.0.0.1:${port}/`, hash, seconds],
  );
}

const host = http.createServer((_q, res) => res.end("<!doctype html>"));
await new Promise((r) => host.listen(0, "127.0.0.1", r));
const browser = await chromium.launch({ headless: true, args: ["--disable-background-networking"] });
for (const cell of cells) {
  const [seconds, flagText] = cell.split(/:(.*)/s);
  const { child, port, args } = await serve(flagText ? flagText.split(" ") : []);
  const page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${host.address().port}/`);
  const r = await hold(page, port, Number(seconds)).catch((e) => ({ error: String(e) }));
  await page.close();
  child.kill();
  console.log(JSON.stringify({ holdS: Number(seconds), serverFlags: flagText || "", chromium: browser.version(), ...r }));
}
await browser.close();
host.close();
