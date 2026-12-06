// FMP4-WT cell P: docs/video-containers/evidence/fmp4-wt.md §1. From the repository's root, after forms.mjs, pack-series
// for both forms and server/scripts/gen_dev_cert.sh:
//   FORMS_DIR=target/fmp4/crc1 LINKS=LOOP,LTE ROUNDS=10 OUT=rows.jsonl NODE_PATH=$(npm root -g) node lab/element/fmp4/run.mjs
import { spawn } from "node:child_process";
import { appendFileSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { codecString, parsePayload, sequence } from "../../../client/decode/av1-payload.js";

const env = process.env;
const ROOT = process.cwd(), DIR = env.FORMS_DIR, OUT = env.OUT || "rows.jsonl";
const LINKS = (env.LINKS || "LOOP,LTE").split(","), ROUNDS = Number(env.ROUNDS || 10), ORDER = (env.ORDER || "c,s,s,c").split(",");
const RELAY = ["--delay-ms", "19", "--rate-kbit", "50000", "--queue-pkts", "3300", "--loss", "0.1"];
const { chromium } = createRequire(import.meta.url)("playwright");

const meta = JSON.parse(readFileSync(path.join(DIR, "c/metadata.json")));
const key = parsePayload(readFileSync(path.join(DIR, "c/000.av1"))).frames[0];
const codec = codecString(sequence(key));
// What series metadata would carry for form m: the key frame's sequence header OBU (it follows a 2-byte temporal delimiter).
const seq = Buffer.from(key.subarray(2, 2 + 2 + key[3])).toString("hex");
const hash = JSON.parse(readFileSync(path.join(ROOT, "client/dev-transport.json"))).cert_sha256;
const kids = [];
const run = (cmd, args) => {
  const c = spawn(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"], detached: true });
  kids.push(c);
  return c;
};
process.on("exit", () => kids.forEach((c) => { try { process.kill(-c.pid, "SIGKILL"); } catch {} }));
const ready = (c, re) => new Promise((ok, no) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) ok(); };
  c.stdout.on("data", read);
  c.stderr.on("data", read);
  c.once("exit", (code) => no(new Error(`exited ${code}: ${out}`)));
});

const PORTS = { c: 4433, s: 4434 };
const cert = ["--cert-pem", "server/dev-cert/cert.pem", "--key-pem", "server/dev-cert/key.pem"];
const servers = Object.entries(PORTS).map(([form, port]) =>
  run("taskset", ["-c", "0-2", "target/release/series-server", "--port", String(port), "--series", path.join(DIR, `${form}.sbnd`), ...cert]));
const host = run("taskset", ["-c", "0-2", "python3", "-m", "http.server", "8790", "--bind", "127.0.0.1"]);
await Promise.all([...servers.map((s) => ready(s, /transport=/)), ready(host, /Serving HTTP/)]);

async function open(form, link, round, slot) {
  let relay = null, tally = "";
  if (link === "LTE") {
    relay = run("taskset", ["-c", "3", "chrt", "-f", "50", "python3", "lab/scripts/link_impair.py", "--self-timing",
      "--udp", "5433:4433", "--udp", "5434:4434", ...RELAY]);
    relay.stdout.on("data", (d) => (tally += d));
    relay.stderr.on("data", (d) => (tally += d));
    await ready(relay, /READY/);
  }
  const port = PORTS[form === "m" ? "c" : form] + (link === "LTE" ? 1000 : 0);
  const query = new URLSearchParams({ form, url: `https://127.0.0.1:${port}/`, hash, n: meta.frameCount, w: meta.width, h: meta.height,
    g: meta.groupLength, rate: meta.rate, codec, seq });
  const browser = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] });
  const row = { link, round, slot, form, clip: path.basename(DIR) };
  try {
    const page = await browser.newPage();
    await page.goto(`http://127.0.0.1:8790/lab/element/fmp4/page.html?${query}`);
    const r = await page.waitForFunction(() => globalThis.__result, null, { timeout: 60000, polling: 50 }).then((h) => h.jsonValue());
    Object.assign(row, r);
  } catch (e) {
    row.error = e.message.split("\n")[0];
  } finally {
    await browser.close();
  }
  if (relay) {
    await new Promise((done) => (relay.exitCode != null ? done() : (relay.once("exit", done), process.kill(-relay.pid, "SIGTERM"))));
    row.void = /VOID/.test(tally);
    row.relay = tally.match(/self-timing[^\n]*/)?.[0];
  }
  return row;
}

for (const link of LINKS) {
  for (let round = 0; round < ROUNDS; round++) {
    for (const [slot, form] of ORDER.entries()) {
      const row = await open(form, link, round, slot);
      appendFileSync(OUT, JSON.stringify(row) + "\n");
      console.log(JSON.stringify(row));
    }
  }
}
process.exit(0);
