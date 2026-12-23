// What a <video> keeps, against the bytes the server sends: docs/client/evidence/what-the-browser-keeps-for-a-video.md §1.
import { spawn } from "node:child_process";
import { appendFileSync, readFileSync, existsSync } from "node:fs";
import { createRequire } from "node:module";
import { parseArgs } from "node:util";

const { chromium } = createRequire(import.meta.url)("playwright");

const { values: opt } = parseArgs({ options: {
  root: { type: "string" }, python: { type: "string" }, cert: { type: "string" }, key: { type: "string" },
  spki: { type: "string" }, rows: { type: "string" }, seed: { type: "string", default: "1" },
  rounds: { type: "string", default: "3" }, port: { type: "string", default: "4433" },
} });

const ORIGIN = `https://localhost:${opt.port}`;
const CODEC = "av01.0.04M.08";
const SEEK_AHEAD = 2.2;
const SEEK_BACK = 0.2;
const QUOTA_MB = 1;
const SENT = `${opt.root}/../sent`;
const LOG = `${opt.root}/../server.log`;

const ARMS = ["src-auto", "src-metadata", "mse", "mse-quota"];

function shuffled(items, seed) {
  let state = seed >>> 0;
  const next = () => (state = (state * 1664525 + 1013904223) >>> 0) / 2 ** 32;
  const out = [...items];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(next() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const sent = () => (existsSync(SENT) ? Number(readFileSync(SENT, "utf8")) : 0);
const logLines = () => (existsSync(LOG) ? readFileSync(LOG, "utf8").trim().split("\n").filter(Boolean) : []);

async function settle(quietMs = 1500, maxMs = 20000) {
  const start = Date.now();
  let last = sent(), quietSince = Date.now();
  while (Date.now() - start < maxMs) {
    await sleep(100);
    const now = sent();
    if (now !== last) [last, quietSince] = [now, Date.now()];
    else if (Date.now() - quietSince >= quietMs) return;
  }
}

function recorder(meta) {
  let bytes = sent(), lines = logLines().length;
  return (step, detail) => {
    const all = logLines();
    const requests = all.slice(lines).map((l) => JSON.parse(l)).filter((r) => r.path || r.reset !== undefined);
    const row = { ...meta, step, udp: sent() - bytes, requests, ...detail };
    [bytes, lines] = [sent(), all.length];
    appendFileSync(opt.rows, JSON.stringify(row) + "\n");
    console.log(meta.arm, step, row.udp, JSON.stringify(detail.state?.buffered ?? detail.buffered ?? ""));
  };
}

async function srcArm(page, record, preload) {
  const url = "/cine.mp4";
  const load = async (step) => {
    await page.goto(`${ORIGIN}/cell.html`);
    await page.evaluate(([u, p]) => loadSrc(u, p), [url, preload]);
    await settle();
    record(step, { state: await page.evaluate(() => state()) });
  };
  await load("load");
  record("seek-ahead", { state: await page.evaluate((t) => seek(t), SEEK_AHEAD), settled: await settle() });
  record("seek-back", { state: await page.evaluate((t) => seek(t), SEEK_BACK), settled: await settle() });
  await load("reload");
}

async function mseArm(page, record) {
  const load = async (step) => {
    await page.goto(`${ORIGIN}/cell.html`);
    const file = await page.evaluate(([u, c]) => loadMse(u, c), ["/cine-frag.mp4", CODEC]);
    const appends = await page.evaluate((n) => appendFragments(0, n), file.fragments);
    await settle();
    record(step, { file, appends: appends.map((a) => a.result), state: await page.evaluate(() => state()) });
  };
  await load("load");
  record("seek-ahead", { state: await page.evaluate((t) => seek(t), SEEK_AHEAD), settled: await settle() });
  record("seek-back", { state: await page.evaluate((t) => seek(t), SEEK_BACK), settled: await settle() });
  record("remove-0-1s", { state: await page.evaluate(() => remove(0, 1)) });
  record("seek-removed", { state: await page.evaluate((t) => seek(t), SEEK_BACK), settled: await settle() });
  await load("reload");
}

async function quotaArm(page, record) {
  await page.goto(`${ORIGIN}/cell.html`);
  const file = await page.evaluate(([u, c]) => loadMse(u, c), ["/long-frag.mp4", CODEC]);
  await settle();
  record("fetch", { file });
  let next = 0, stuckAt = -1;
  const appends = [];
  while (next < file.fragments) {
    const rows = await page.evaluate(([a, b]) => appendFragments(a, b), [next, file.fragments]);
    appends.push(...rows);
    const last = rows.at(-1);
    if (last.result === "ok") break;
    if (last.fragment === stuckAt) break;
    [next, stuckAt] = [last.fragment, last.fragment];
    const end = last.buffered.at(-1)?.[1] ?? 0;
    appends.push({ moveTo: end - 0.2, state: await page.evaluate((t) => seek(t), end - 0.2) });
  }
  record("append-through-quota", { appends, state: await page.evaluate(() => state()) });
  record("seek-back", { state: await page.evaluate((t) => seek(t), SEEK_BACK), settled: await settle() });
}

async function run(arm, round) {
  const args = ["--no-proxy-server", "--host-resolver-rules=MAP localhost 127.0.0.1", `--origin-to-force-quic-on=localhost:${opt.port}`,
    `--ignore-certificate-errors-spki-list=${opt.spki}`];
  if (arm === "mse-quota") args.push(`--mse-video-buffer-size-limit-mb=${QUOTA_MB}`);
  const browser = await chromium.launch({ args });
  const page = await (await browser.newContext()).newPage();
  const record = recorder({ round, arm, browser: browser.version() });
  try {
    if (arm.startsWith("src-")) await srcArm(page, record, arm.slice(4) === "auto" ? "auto" : "metadata");
    else if (arm === "mse") await mseArm(page, record);
    else await quotaArm(page, record);
  } catch (e) {
    record("error", { error: String(e) });
  }
  await browser.close();
}

const server = spawn(opt.python, [new URL("./h3_server.py", import.meta.url).pathname, "--root", opt.root,
  "--cert", opt.cert, "--key", opt.key, "--port", opt.port, "--sent", SENT], { stdio: ["ignore", "pipe", "inherit"] });
server.stdout.on("data", (d) => appendFileSync(LOG, d));
await sleep(1500);
for (let round = 0; round < Number(opt.rounds); round++) {
  for (const arm of shuffled(ARMS, Number(opt.seed) + round)) await run(arm, round);
}
server.kill();
