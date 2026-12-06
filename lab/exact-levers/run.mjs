// The exact path's levers, each alone and together, interleaved: lab/exact-levers/README.md. The C arms, option C
// through lab/exact-race's relay and session module (`lab/exact-race/build.sh` first): lab/exact-race/README.md.
//
//   node lab/exact-levers/run.mjs DIR LOSSY_ID --arms a,b,... [--rounds N] [--link "OPTIONS"] [--drops FILE] [--rest MS] [--after MS] [--freeze MS] [--relay-log FILE] [--out ROWS.jsonl]
//     DIR as scripts/demo-series.sh wrote it; --link as lab/scripts/link_impair.py takes it, both sessions on one queue;
//     --drops, the relay's drop log, its monotonic ns read on the epoch clock by each row's `monoToEpochMs`
import { spawn } from "node:child_process";
import { appendFileSync, readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";

const ROOT = new URL("../..", import.meta.url).pathname;
const [dir, id] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROUNDS = Number(arg("--rounds", 10));
const LINK = arg("--link");
const OUT = arg("--out");
const DROPS = arg("--drops");
const RELAY_LOG = arg("--relay-log");
const monoToEpochMs = () => Date.now() - Number(process.hrtime.bigint() / 1000000n);
const REST_MS = Number(arg("--rest", 10000));
/** ms from a during press's label to the next jump; a refill not done by then is cut (`summary.mjs`). */
const AFTER_MS = Number(arg("--after", 3000));
/** ms the relay is stopped from the first press, past the downloader's 3 s stall, to force a re-dial in a C arm; 0 none. */
const FREEZE_MS = Number(arg("--freeze", 0));
const WARM = (kind) => `/lab/exact-levers/warm/${id.split("-")[0]}-${kind}.j2c`;
/** Each arm: the page's `?exact=`, the exact server's flags, and for option C the relay's `--exact-rank`. */
const ARMS = {
  base: {},
  pause: { exact: { pause: true } },
  warmTile: { exact: { warm: WARM("tile") } },
  warmFlat: { exact: { warm: WARM("flat") } },
  iw: { server: "--initial-window-bytes 38400" },
  all: { exact: { pause: true, warm: WARM(arg("--warm", "tile")) }, server: "--initial-window-bytes 38400" },
  pauseIw: { exact: { pause: true }, server: "--initial-window-bytes 38400" },
  C: { one: 1 },
  Cunranked: { one: 0 },
  Cpause: { one: 1, exact: { pause: true } },
  CwarmTile: { one: 1, exact: { warm: WARM("tile") } },
  Call: { one: 1, exact: { pause: true, warm: WARM(arg("--warm", "tile")) } },
};
const RELAY = 4435;
const arms = arg("--arms", "base,pause,warmTile,warmFlat,iw,all").split(",");
for (const a of arms) if (!ARMS[a]) throw new Error(`no arm ${a}`);
/** Two presses a load, each a jump to a part of the series the view has not fetched yet. */
const FRAMES = [25, 44];

/** Williams' design: each arm follows each other arm once over a pair of rounds. */
function williams(n, round) {
  const first = [0];
  for (let k = 1, lo = 1, hi = n - 1; k < n; k++) first.push(k % 2 ? lo++ : hi--);
  const row = first.map((x) => (x + Math.floor(round / 2)) % n);
  return round % 2 && n % 2 ? row.reverse() : row;
}

const children = [];
const stop = (list = children) => { for (const c of list.splice(0)) try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", () => stop());
const run = (cmd, args, env = {}) => {
  const child = spawn(cmd, args, { cwd: ROOT, stdio: ["ignore", "pipe", "pipe"], detached: true, env: { ...process.env, ...env } });
  return child;
};
const started = (child, re) => new Promise((resolve, reject) => {
  let out = "";
  const read = (d) => { out += d; if (re.test(out)) resolve(); };
  child.stdout.on("data", read);
  child.stderr.on("data", read);
  child.once("exit", (c) => reject(new Error(`exited ${c}: ${out}`)));
});

if (LINK) {
  const link = run("python3", ["lab/scripts/link_impair.py", "--udp", "5433:4433", "--udp", "5434:4434", "--udp", `${RELAY + 1000}:${RELAY}`, ...LINK.split(/\s+/), ...(DROPS ? ["--drop-log", DROPS] : [])]);
  children.push(link);
  await started(link, /READY/);
}

async function pair(arm) {
  const env = { EXACT_SERVER_ARGS: ARMS[arm].server ?? "", ...(LINK && { DIAL_PORTS: "5433 5434" }) };
  const p = run("scripts/demo-pair.sh", [dir, id], env);
  await started(p, /demo pair ready/);
  if (ARMS[arm].one === undefined) return [p];
  // Option C: both series' servers behind the relay, the only peer the page dials; the exact series named by its URL.
  const cert = ["--cert-pem", "server/dev-cert/cert.pem", "--key-pem", "server/dev-cert/key.pem"];
  const relay = run(`${process.env.CARGO_TARGET_DIR ?? "target"}/release/one-session-relay`, ["--port", String(RELAY), "--exact-rank", String(ARMS[arm].one), ...cert]);
  await started(relay, /relay port=/);
  if (RELAY_LOG) relay.stderr.on("data", (d) => appendFileSync(RELAY_LOG, `[relay ${new Date().toISOString()}] ${d}`));
  const at = `https://127.0.0.1:${LINK ? RELAY + 1000 : RELAY}/`;
  const { cert_sha256 } = JSON.parse(readFileSync(`${ROOT}target/demo-pair/lossy-transport.json`, "utf8"));
  writeFileSync(`${ROOT}target/demo-pair/lossy-transport.json`, JSON.stringify({ wt_url: at, cert_sha256 }));
  writeFileSync(`${ROOT}target/demo-pair/exact-transport.json`, JSON.stringify({ wt_url: `${at}?one=exact`, cert_sha256 }));
  return [p, relay];
}

/** The label's writes and each `l` keydown, on the epoch clock the view worker's stamps use. */
function watch() {
  globalThis.__log = [];
  const epoch = (t) => performance.timeOrigin + t;
  addEventListener("keydown", (e) => e.key === "l" && globalThis.__log.push({ id: "press", t: epoch(e.timeStamp) }), true);
  addEventListener("DOMContentLoaded", () => {
    for (const id of ["quality", "status"]) {
      const el = document.getElementById(id);
      new MutationObserver(() => globalThis.__log.push({ id, t: epoch(performance.now()), text: el.hidden ? "" : el.textContent }))
        .observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
    }
  });
}

/** One load: a fresh context, the fill to its end, then each press after a jump, `when` "during" the view's download of the new part or at "rest". */
async function load(browser, round, arm, when, relay) {
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 } });
  if (ARMS[arm].one !== undefined) await context.route("**/client/transport/ts/dist/session.js", (r) => r.fulfill({ path: `${ROOT}lab/exact-race/dist/session.js`, contentType: "text/javascript" }));
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  if (RELAY_LOG) page.on("console", (m) => appendFileSync(RELAY_LOG, `[console ${new Date().toISOString()}] ${m.text()}\n`));
  await page.addInitScript(watch);
  const exact = ARMS[arm].exact ? `&exact=${encodeURIComponent(JSON.stringify(ARMS[arm].exact))}` : "";
  await page.goto(`http://127.0.0.1:8765/?stages=1${exact}`);
  const log = () => page.evaluate(() => globalThis.__log);
  const until = async (pred, ms) => {
    for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(5)) if (pred(await log())) return true;
    throw new Error(`${arm} ${when}: timed out, ${errors.join("; ") || (await log()).findLast((e) => e.id === "status")?.text}`);
  };
  const last = (l, id) => l.findLast((e) => e.id === id)?.text ?? "";
  await until((l) => /fill \d+ ms/.test(last(l, "status")), 180000);
  await page.waitForFunction(() => globalThis.__stages);
  await page.evaluate(() => globalThis.__stages.armed);
  await page.waitForTimeout(1000);
  const presses = [];
  for (const i of FRAMES) {
    const step = await page.evaluate(() => performance.timeOrigin + performance.now());
    await page.locator("#slice").fill(String(i));
    await until((l) => last(l, "status").startsWith(`frame ${i + 1} of`) && last(l, "quality") === "AV1 view", 60000);
    if (when === "rest") await page.waitForTimeout(REST_MS);
    if (FREEZE_MS && relay && !presses.length) {
      process.kill(relay.pid, "SIGSTOP");
      setTimeout(() => process.kill(relay.pid, "SIGCONT"), FREEZE_MS);
    }
    await page.keyboard.press("l");
    await until((l) => last(l, "quality").startsWith("✓ Lossless"), 60000);
    const l = await log();
    presses.push({ i, step, press: l.findLast((e) => e.id === "press").t, label: l.findLast((e) => e.id === "quality").t });
    await page.waitForTimeout(when === "rest" ? 0 : AFTER_MS);
  }
  const { asks, views } = await page.evaluate(() => globalThis.__stages.log());
  const fillMs = Number(last(await log(), "status").match(/fill (\d+) ms/)?.[1]);
  await context.close();
  return presses.map((p, order) => {
    const next = presses[order + 1]?.step ?? Infinity;
    // The view's frames between this jump and the next: its download of the new part.
    const got = views.filter(([, t]) => t >= p.step && t < next);
    return {
      round, arm, when, order: order + 1, link: LINK ?? "loopback", fillMs, monoToEpochMs: monoToEpochMs(), ...p,
      viewFrames: got.length, viewDoneMs: got.length ? Math.max(...got.map(([, t]) => t)) - p.step : null,
      ...asks.find((a) => a.i === p.i), errors,
    };
  });
}

const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
const plan = [];
for (let r = 0; r < ROUNDS; r++) {
  const order = williams(arms.length, r).map((k) => arms[k]);
  // Each round both kinds of load, their order alternating by round.
  for (const when of r % 2 ? ["rest", "during"] : ["during", "rest"]) for (const arm of order) plan.push([r, arm, when]);
}
for (const [r, arm, when] of plan) {
  const ps = await pair(arm);
  try {
    for (const row of await load(browser, r, arm, when, ps[1])) {
      const line = JSON.stringify(row);
      if (OUT) appendFileSync(OUT, `${line}\n`);
      console.log(line.slice(0, 200));
    }
  } catch (e) {
    const line = JSON.stringify({ round: r, arm, when, link: LINK ?? "loopback", error: String(e.message) });
    if (OUT) appendFileSync(OUT, `${line}\n`);
    console.log(line);
  } finally {
    for (const p of ps) try { process.kill(-p.pid, "SIGKILL"); } catch {}
    await new Promise((res) => setTimeout(res, 500));
  }
}
await browser.close();
stop();
