// The HTTP/3 comparison from this runner: W (the product's WebTransport) against S (lab/host/h3.sh's nginx on 4434), every
// cell every round, the arms in lab/order.mjs's order, each check a fresh browser context. One `h3 {…}` line a check, times in
// epoch ms on the page's clock; round 0 is the warm-up. docs/transport/delivery-prior-art.md §8.1; read by h3_read.py.
//
//   LAB_HOST_URL=https://<name>/ NODE_PATH=$(npm root -g) node lab/net-client/h3.mjs    ask.json: {"check": "h3", "rounds": 17}
import { existsSync, mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import path from "node:path";
import { order } from "../order.mjs";
import { ARMS, ASK_AFTER_MS, C1X_FRAME, C2A_FRAME, C2_FRAMES, DEFAULT_CELLS, IN_FLIGHT, SEEK_FRAME, askVoid, fillRequests, framesVoid, hashes,
  mp4Parts, rangeParts, reading, resourcesVoid } from "./h3-cells.mjs";
import { elementVoid, fileEnd, requests } from "./netlog.mjs";

const ROOT = new URL("../..", import.meta.url).pathname;
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const ask = JSON.parse(readFileSync(new URL("ask.json", import.meta.url), "utf8"));
const SERIES = { dbt: "dbts_b1", av1: "usb_cine-q8-g8", exact: "usb_cine", ...ask.series };
const ELEMENT_MS = 30_000;
const CHECK_MS = 180_000;
const name = new URL(process.env.LAB_HOST_URL).hostname;
const S = `https://${name}:4434/h3/`;
const COLD = `https://${name}:4433/h3-cold/`;
const args = [`--origin-to-force-quic-on=${name}:4434`, ...(process.env.CHROME_ARGS ?? "").split(" ").filter(Boolean)];
const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const deadline = (ms) => new Promise((ok) => setTimeout(ok, ms).unref());

/** UDP datagrams the kernel dropped for a full receive buffer, IPv4 and IPv6 together (rounds.mjs's count). */
function rcvbufErrors() {
  const [names, values] = readFileSync("/proc/net/snmp", "utf8").split("\n").filter((l) => l.startsWith("Udp:")).map((l) => l.split(/\s+/));
  const v6 = existsSync("/proc/net/snmp6") && readFileSync("/proc/net/snmp6", "utf8").match(/^Udp6RcvbufErrors\s+(\d+)/m);
  return Number(values[names.indexOf("RcvbufErrors")]) + Number(v6?.[1] ?? 0);
}

const json = async (url) => {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  return r.json();
};
const manifest = Object.fromEntries(await Promise.all(Object.values(SERIES).map(async (id) => [id, await json(`${S}data/${id}/manifest.json`)])));
const wUrl = process.env.H3_W ? JSON.parse(process.env.H3_W)
  : Object.fromEntries(await Promise.all(Object.values(SERIES).map(async (id) => [id, (await json(`https://${name}/wt/${id}/dev-transport.json`)).wt_url])));
const dbt = manifest[SERIES.dbt];
const av1 = manifest[SERIES.av1];
const exact = manifest[SERIES.exact];
const at = (id, file, check) => `${S}data/${id}/${file}?check=${check}`;
const frameFile = (i) => `f/${String(i).padStart(3, "0")}`;

/** A fresh context on S's page (or, cold, the page routed locally at W's port, so no connection is up); `run(page)`'s row. */
async function inContext(browser, cold, run) {
  const context = await browser.newContext();
  if (cold) {
    await context.route(`${COLD}**`, (route) => {
      const name = path.basename(new URL(route.request().url()).pathname);
      const file = name === "session.js" ? path.join(ROOT, "client/transport/ts/dist/session.js")
        : path.join(ROOT, "lab/net-client/h3", name.endsWith(".js") ? name : "index.html");
      route.fulfill({ path: file });
    });
  }
  try {
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.goto(cold ? COLD : S);
    await page.waitForFunction(() => globalThis.__ready, null, { timeout: 30_000 });
    const row = await Promise.race([run(page), deadline(CHECK_MS).then(() => ({ void: `no answer in ${CHECK_MS} ms` }))]);
    return errors.length ? { ...row, pageErrors: errors } : row;
  } finally {
    await context.close();
  }
}

/** W, or WW: sessions dialled and ready first; then a fill, and 1 s after its end one ask (C1x on the exact series, C2a). */
async function w(page, cell) {
  const [fillId, askId, askFrame, to] = cell === "C1" ? [SERIES.av1, SERIES.exact, C1X_FRAME, av1.frameCount - 1]
    : [SERIES.dbt, SERIES.dbt, C2A_FRAME, C2_FRAMES - 1];
  const dial = { fill: await page.evaluate(([u]) => wOpen("fill", u), [wUrl[fillId]]) };
  if (askId !== fillId) dial.ask = await page.evaluate(([u]) => wOpen("ask", u), [wUrl[askId]]);
  const fill = await page.evaluate(([n]) => wFill("fill", 0, n, 120_000), [to]);
  const fillVoid = framesVoid(fill.frames, hashes(manifest[fillId], 0, to)) ?? (fill.errors.length ? fill.errors[0] : null);
  await sleep(Math.max(0, fill.ask + reading(fill).ms + 1000 - Date.now()));
  const one = await page.evaluate(([key, i]) => wAsk(key, i), [askId === fillId ? "fill" : "ask", askFrame]);
  await page.evaluate(() => wClose());
  return {
    dialMs: dial,
    [cell === "C1" ? "C1f" : "C2r"]: fillVoid ? { void: fillVoid } : reading(fill),
    [cell === "C1" ? "C1x" : "C2a"]: framesVoid(one.frames, hashes(manifest[askId], askFrame)) ? { void: "the asked frame off its hash" } : reading(one),
  };
}

/** Sf in C1: the MP4 as one GET, frames stamped at their sample ends; 1 s after, the exact series' frame as one GET. */
async function sMp4(page, check) {
  const fill = await page.evaluate(([u, parts]) => sGet(u, parts), [at(SERIES.av1, av1.mp4.file, check), mp4Parts(av1.mp4)]);
  const sampleHashes = Object.fromEntries(av1.mp4.samples.map((s, i) => [i, s.sha256]));
  await sleep(Math.max(0, fill.ask + reading(fill).ms + 1000 - Date.now()));
  const f = exact.frames[C1X_FRAME];
  const one = await page.evaluate(([u, parts]) => sGet(u, parts), [at(SERIES.exact, frameFile(C1X_FRAME), check), [{ i: C1X_FRAME, start: 0, end: f.length }]]);
  return sChecked(page, [at(SERIES.av1, av1.mp4.file, check), at(SERIES.exact, frameFile(C1X_FRAME), check)], {
    C1f: framesVoid(fill.frames, sampleHashes) ?? reading(fill),
    C1x: framesVoid(one.frames, hashes(exact, C1X_FRAME)) ?? reading(one),
  });
}

/** Sr in C2: frames 0-15 as one range of the whole file; 1 s after, frame 40 as one GET. */
async function sRange(page, check) {
  const parts = rangeParts(dbt, 0, C2_FRAMES - 1);
  const fill = await page.evaluate(([u, p, r]) => sGet(u, p, r), [at(SERIES.dbt, "all", check), parts, [0, parts.at(-1).end - 1]]);
  await sleep(Math.max(0, fill.ask + reading(fill).ms + 1000 - Date.now()));
  const f = dbt.frames[C2A_FRAME];
  const one = await page.evaluate(([u, p]) => sGet(u, p), [at(SERIES.dbt, frameFile(C2A_FRAME), check), [{ i: C2A_FRAME, start: 0, end: f.length }]]);
  return sChecked(page, [at(SERIES.dbt, "all", check), at(SERIES.dbt, frameFile(C2A_FRAME), check)], {
    C2r: framesVoid(fill.frames, hashes(dbt, 0, C2_FRAMES - 1)) ?? reading(fill),
    C2a: framesVoid(one.frames, hashes(dbt, C2A_FRAME)) ?? reading(one),
  });
}

/** Sf in C2: sixteen GETs, one a frame, issued together. */
async function sFramesCheck(page, check) {
  const urls = [...Array(C2_FRAMES).keys()].map((i) => at(SERIES.dbt, frameFile(i), check));
  const fill = await page.evaluate(([u]) => sFrames(u), [urls]);
  return sChecked(page, urls, { C2f: framesVoid(fill.frames, hashes(dbt, 0, C2_FRAMES - 1)) ?? reading(fill) });
}

/** Each reading as it is, or void by its frames (a string) or by Resource Timing (every reading of the check). */
async function sChecked(page, expected, readings, reuse = true) {
  const entries = await page.evaluate(() => resources());
  const why = resourcesVoid(entries, expected, { reuse });
  return Object.fromEntries(Object.entries(readings).map(([k, v]) => [k, why ? { void: why } : typeof v === "string" ? { void: v } : v]));
}

/** C0: frame 0 of the DBT series from a context with no connection up, the dial inside the clock in both arms. */
async function cold(page, arm, check) {
  if (arm === "W") {
    const r = await page.evaluate(([u]) => wCold(u, 0, 60_000), [wUrl[SERIES.dbt]]);
    return { C0: framesVoid(r.frames, hashes(dbt, 0)) ? { void: "frame 0 off its hash" } : reading(r), readyMs: r.readyAt - r.ask };
  }
  const r = await page.evaluate(([u, p]) => sGet(u, p), [at(SERIES.dbt, frameFile(0), check), [{ i: 0, start: 0, end: dbt.frames[0].length }]]);
  return sChecked(page, [at(SERIES.dbt, frameFile(0), check)], { C0: framesVoid(r.frames, hashes(dbt, 0)) ?? reading(r) }, false);
}

/** Se: the MP4 as the element's `src` in a browser of its own writing the net log, every media request read from it. */
async function element(check) {
  const dir = mkdtempSync(path.join(tmpdir(), "h3-netlog-"));
  const log = path.join(dir, "net.json");
  const browser = await chromium.launch({ args: [...args, `--log-net-log=${log}`] });
  let row;
  try {
    row = await inContext(browser, false, (page) => page.evaluate(([u, ms]) => sElement(u, ms), [at(SERIES.av1, av1.mp4.file, check), ELEMENT_MS]));
  } finally {
    await browser.close();
  }
  try {
    const net = JSON.parse(readFileSync(log, "utf8"));
    const media = requests(net, (u) => u.includes(`check=${check}`), { host: name, port: 4434 });
    const [page] = requests(net, (u) => u === S, { host: name, port: 4434 });
    const lastByteAt = fileEnd(media, av1.mp4.bytes);
    const why = row.void ?? elementVoid(media, page) ?? (row.bufferedAt ? null : `not buffered whole in ${ELEMENT_MS} ms`)
      ?? (lastByteAt ? null : "no request reached the file's last byte");
    const ranges = media.map((r) => ({ range: r.range, contentRange: r.contentRange, status: r.status }));
    return { C1e: why ? { void: why } : { ms: lastByteAt - row.ask, firstFrameMs: row.firstFrameAt && row.firstFrameAt - row.ask,
      loadedDataMs: row.loadedDataAt && row.loadedDataAt - row.ask }, ranges };
  } catch (e) {
    return { C1e: { void: `net log unread: ${e.message}` } };
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

/** C3's W or WW: a session ready first; the fill, the ask at ASK_AFTER_MS, the rest re-asked when the asked frame lands. */
async function wAskCheck(page) {
  await page.evaluate(([u]) => wOpen("fill", u), [wUrl[SERIES.dbt]]);
  const r = await page.evaluate(([n, i, after]) => wAskFill("fill", 0, n, i, after, 120_000), [C2_FRAMES - 1, C2A_FRAME, ASK_AFTER_MS]);
  await page.evaluate(() => wClose());
  const why = askVoid(r) ?? framesVoid(r.frames, hashes(dbt, 0, C2_FRAMES - 1)) ?? framesVoid([r.asked], hashes(dbt, C2A_FRAME))
    ?? (r.errors.length ? r.errors[0] : null);
  return askRow(r, why);
}

function askRow(r, why) {
  if (why) return { C3ask: { void: why }, C3fill: { void: why } };
  return { C3ask: { ms: r.asked.at - r.ask }, C3fill: reading({ ask: r.fillAsk, frames: r.frames }), restFrom: r.rest };
}

/** C3's Sa or Sb: C2r's range GET, then frame 40's GET at ASK_AFTER_MS, aborting the range first (Sa) or beside it (Sb). */
async function sAskCheck(page, arm, check) {
  const parts = rangeParts(dbt, 0, C2_FRAMES - 1);
  const fill = { url: at(SERIES.dbt, "all", check), from: 0, ends: parts.map((p) => p.end) };
  const askUrl = at(SERIES.dbt, frameFile(C2A_FRAME), check);
  const r = await page.evaluate(([a, f, p, q, after]) => sAsk(a, f, p, q, after), [arm, fill, parts, { url: askUrl, i: C2A_FRAME }, ASK_AFTER_MS]);
  const why = askVoid(r) ?? framesVoid(r.frames, hashes(dbt, 0, C2_FRAMES - 1)) ?? framesVoid([r.asked], hashes(dbt, C2A_FRAME));
  return sChecked(page, [fill.url, askUrl], askRow(r, why));
}

/** C4's W: C2r's clean fill on a ready session. */
async function wFillCheck(page) {
  await page.evaluate(([u]) => wOpen("fill", u), [wUrl[SERIES.dbt]]);
  const fill = await page.evaluate(([n]) => wFill("fill", 0, n, 120_000), [C2_FRAMES - 1]);
  await page.evaluate(() => wClose());
  const why = framesVoid(fill.frames, hashes(dbt, 0, C2_FRAMES - 1)) ?? (fill.errors.length ? fill.errors[0] : null);
  return { C4: why ? { void: why } : reading(fill) };
}

/** C4's Sf, K1, K4 and g4: frames 0-15 by IN_FLIGHT[arm] requests at a time. */
async function sFillCheck(page, arm, check) {
  const requests = fillRequests(arm, dbt, (i) => at(SERIES.dbt, frameFile(i), check), at(SERIES.dbt, "all", check));
  const r = await page.evaluate(([q, k]) => sFill(q, k), [requests, IN_FLIGHT[arm]]);
  const why = r.mostInFlight > IN_FLIGHT[arm] ? `${r.mostInFlight} requests in flight` : framesVoid(r.frames, hashes(dbt, 0, C2_FRAMES - 1));
  return { ...await sChecked(page, [...new Set(requests.map((q) => q.url))], { C4: why ?? reading(r) }), mostInFlight: r.mostInFlight };
}

/** C1s: the element's seek to frame SEEK_FRAME at `loadedmetadata`, in a browser of its own writing the net log. */
async function seek(check) {
  const dir = mkdtempSync(path.join(tmpdir(), "h3-netlog-"));
  const log = path.join(dir, "net.json");
  const browser = await chromium.launch({ args: [...args, `--log-net-log=${log}`] });
  let row;
  try {
    row = await inContext(browser, false, (page) => page.evaluate(([u, share, ms]) => sSeek(u, share, ms),
      [at(SERIES.av1, av1.mp4.file, check), SEEK_FRAME / av1.frameCount, ELEMENT_MS]));
  } finally {
    await browser.close();
  }
  try {
    const net = JSON.parse(readFileSync(log, "utf8"));
    const media = requests(net, (u) => u.includes(`check=${check}`), { host: name, port: 4434 });
    const [page] = requests(net, (u) => u === S, { host: name, port: 4434 });
    const lastByteAt = fileEnd(media, av1.mp4.bytes);
    const why = row.void ?? row.error ?? elementVoid(media, page) ?? (row.seekedAt ? null : `no seeked in ${ELEMENT_MS} ms`);
    const ranges = media.map((r) => ({ range: r.range, contentRange: r.contentRange, status: r.status, lastByteAt: r.lastByteAt }));
    return { C1s: why ? { void: why } : { seekedMs: row.seekedAt - row.seekAt, firstFrameMs: row.firstFrameAt && row.firstFrameAt - row.seekAt,
      seekAfterSrcMs: row.seekAt - row.ask, afterTheLoad: lastByteAt !== null && lastByteAt <= row.seekAt }, ranges };
  } catch (e) {
    return { C1s: { void: `net log unread: ${e.message}` } };
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

const browser = await chromium.launch({ args });
const settings = await inContext(browser, false, async (page) => ({
  canPlay: av1.mp4?.codecs ? await page.evaluate(([t]) => canPlay(t), [`video/mp4; codecs="${av1.mp4.codecs}"`]) : null,
}));
const cells = (ask.cells ?? DEFAULT_CELLS).map((cell) => [cell, ARMS[cell].filter((arm) =>
  !["Se", "Sk"].includes(arm) || settings.canPlay === "probably")]);
console.log(`h3 settings ${JSON.stringify({
  chromium: browser.version(), playwright: require("playwright/package.json").version, args, series: SERIES, canPlay: settings.canPlay,
  cells: Object.fromEntries(cells),
  bytes: { [SERIES.dbt]: dbt.frames.slice(0, C2_FRAMES).reduce((n, f) => n + f.length, 0), [SERIES.av1]: av1.bytes, mp4: av1.mp4?.bytes,
    mp4OverFrames: av1.mp4?.overFrames, [SERIES.exact]: exact.frames[C1X_FRAME].length },
})}`);

let checks = 0;
for (let round = 0; round < ask.rounds; round++) {
  for (const [cell, arms] of cells) {
    for (const arm of order(arms, round)) {
      const check = `${round}-${cell}-${arm}-${Date.now()}`;
      const drops = rcvbufErrors();
      const t0 = Date.now();
      let row;
      try {
        if (cell === "C0") row = await inContext(browser, true, (page) => cold(page, arm, check));
        else if (cell === "C3") row = await inContext(browser, false, (page) => (arm.startsWith("W") ? wAskCheck(page) : sAskCheck(page, arm, check)));
        else if (cell === "C4") row = await inContext(browser, false, (page) => (arm === "W" ? wFillCheck(page) : sFillCheck(page, arm, check)));
        else if (cell === "C1s") row = await seek(check);
        else if (arm === "W" || arm === "WW") row = await inContext(browser, false, (page) => w(page, cell));
        else if (arm === "Se") row = await element(check);
        else if (cell === "C1") row = await inContext(browser, false, (page) => sMp4(page, check));
        else row = await inContext(browser, false, (page) => (arm === "Sr" ? sRange(page, check) : sFramesCheck(page, check)));
      } catch (e) {
        row = { void: e.message.split("\n")[0] };
      }
      console.log(`h3 ${JSON.stringify({ round, cell, arm, check, t0, t1: Date.now(), rcvbufErrors: rcvbufErrors() - drops, ...row })}`);
      checks++;
    }
  }
}
await browser.close();
console.log(`h3: ${checks} checks`);
