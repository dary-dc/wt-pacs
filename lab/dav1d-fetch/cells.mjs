// One cold load of the product's viewer for docs/client/evidence/dav1d-fetched-on-need.md §2026-12-22: README §Demo's pair
// started from an arm's checkout, its sessions and its static host through one lab/scripts/link_impair.py, a fresh
// headless Chromium; every request of the page and its workers with its body bytes.
//
//   node lab/dav1d-fetch/cells.mjs ARM_ROOT DIR ID --route accepted|refused|failed [--link "OPTIONS"]
//     refused: the lab's refuseWebCodecs; failed: WebCodecs fails the top unit of frame FAIL_AT once a worker, then every
//     frame is stepped to and the ones the page could not show are named
//   prints one JSON row; times are ms on the page's clock, from navigation
import { spawn } from "node:child_process";
import { readFileSync, statSync } from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";

const [root, dir, id] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const ROUTE = arg("--route", "accepted");
const LINK = arg("--link", "");
const FAIL_AT = 3;
const HERE = path.dirname(new URL(import.meta.url).pathname);
const n = JSON.parse(readFileSync(path.join(dir, `${id}.metadata.json`))).frameCount;
const children = [];
const stop = () => { for (const c of children.splice(0)) try { process.kill(-c.pid, "SIGKILL"); } catch {} };
process.on("exit", stop);
const run = (cmd, args, env = {}) => {
  const child = spawn(cmd, args, { cwd: root, stdio: ["ignore", "pipe", "pipe"], detached: true, env: { ...process.env, ...env } });
  child.out = "";
  for (const s of [child.stdout, child.stderr]) s.on("data", (d) => (child.out += d));
  children.push(child);
  return child;
};
const started = (child, re) => new Promise((resolve, reject) => {
  const t = setInterval(() => re.test(child.out) && (clearInterval(t), resolve()), 20);
  child.once("exit", (c) => (clearInterval(t), reject(new Error(`exited ${c}: ${child.out.slice(-400)}`))));
});

const pair = run("scripts/demo-pair.sh", [dir, id], { DIAL_PORTS: "5433 5434" });
const relay = run("python3", [path.join(HERE, "../scripts/link_impair.py"), "--udp", "5433:4433", "--udp", "5434:4434",
  "--tcp", "8443:8765", "--tcp-rate", "shared", ...LINK.split(/\s+/).filter(Boolean)]);
await Promise.all([started(pair, /demo pair ready/), started(relay, /READY/)]);

function watch() {
  globalThis.__log = [];
  addEventListener("DOMContentLoaded", () => {
    for (const id of ["quality", "overlay", "status"]) {
      const el = document.getElementById(id);
      new MutationObserver(() => globalThis.__log.push({ t: performance.now(), id, text: el.hidden ? "" : el.textContent,
        frame: Number(document.getElementById("status").textContent.match(/^frame (\d+)/)?.[1]) }))
        .observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
    }
  });
}

/** av1-webcodecs.js as served, but the top unit of frame FAIL_AT fails once in each worker: the same lever for every arm. */
const failing = (src) => {
  const old = 'export const picture = (bytes, unit, which = "top", out) => stream(which).picture(bytes, unit, out);';
  if (!src.includes(old)) throw new Error("av1-webcodecs.js: picture() not as expected");
  return src.replace(old, `let forced = false;\nexport const picture = (bytes, unit, which = "top", out) => {\n` +
    `  if (which === "top" && unit?.index === ${FAIL_AT} && !forced) return (forced = true), Promise.reject(new Error("lab: forced decode error"));\n` +
    `  return stream(which).picture(bytes, unit, out);\n};`);
};

const row = { id, root, route: ROUTE, link: LINK };
const levers = ROUTE === "refused" ? `&opts=${encodeURIComponent(JSON.stringify({ refuseWebCodecs: true }))}` : "";
const browser = await createRequire(import.meta.url)("playwright").chromium.launch();
try {
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 } });
  if (ROUTE === "failed") {
    await context.route("**/client/decode/av1-webcodecs.js", async (r) => {
      const res = await r.fetch();
      await r.fulfill({ response: res, body: failing(await res.text()) });
    });
  }
  const requests = [];
  context.on("requestfinished", (r) => requests.push({ path: new URL(r.url()).pathname }));
  const page = await context.newPage();
  await page.addInitScript(watch);
  const log = () => page.evaluate(() => globalThis.__log);
  const until = async (pred, ms) => {
    for (const end = Date.now() + ms; Date.now() < end; await page.waitForTimeout(20)) if (pred(await log())) return true;
    return false;
  };
  const status = (l) => l.findLast((e) => e.id === "status")?.text ?? "";
  await page.goto(`http://127.0.0.1:8443/?overlay=1${levers}`);
  const picture = (l) => l.find((e) => e.id === "overlay" && e.text);
  await until(picture, 120000);
  row.firstPictureMs = Math.round(picture(await log())?.t) || null;
  row.firstRoute = picture(await log())?.text.split(" ")[0] ?? null;
  row.filled = await until((l) => /fill \d+ ms/.test(status(l)), ROUTE === "failed" ? 30000 : 120000);
  row.fillMs = row.filled ? Number(status(await log()).match(/fill (\d+) ms/)[1]) : null;
  row.status = status(await log());
  if (ROUTE === "failed") {
    row.unshown = [];
    await page.keyboard.press("Home");
    for (let i = 0; i < n; i++) {
      await page.waitForTimeout(120);
      const s = await page.evaluate(() => [document.getElementById("status").textContent, document.getElementById("overlay").textContent]);
      if (!s[0].startsWith(`frame ${i + 1} `) || !s[1]) row.unshown.push(i);
      await page.keyboard.press("ArrowRight");
    }
  }
  await page.waitForTimeout(300);
  const dav1d = requests.filter((r) => /dav1d/.test(r.path));
  row.dav1dRequests = dav1d.map((r) => r.path);
  // Each file asked once at least, at its size on disk (the dev host does not compress); the protocol's sizes do not count cache hits.
  row.dav1dBytes = [...new Set(row.dav1dRequests)].reduce((s, p) => s + statSync(path.join(root, p)).size, 0);
  row.requests = requests.length;
} catch (e) {
  row.error = e.message;
} finally {
  await browser.close();
}
await new Promise((done) => (relay.once("exit", done), process.kill(relay.pid, "SIGTERM")));
row.relay = relay.out.trim().split("\n").filter((s) => !/^READY/.test(s));
stop();
console.log(JSON.stringify(row));
process.exit(0);
