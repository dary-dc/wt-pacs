// LIST-PHONE-REVIEW: the series list blind, on a stub host (static files of a tree, /series/index.json and /series/<id>/metadata faked).
//   NODE_PATH=$(npm root -g) node list-review.mjs <tree> <outdir> [label]
import http from "node:http";
import { readFileSync, existsSync, mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");

const [TREE, OUT, LABEL = "tree"] = process.argv.slice(2);
mkdirSync(OUT, { recursive: true });
const D = "0123456789abcdef";
const exact = (id, n = 50, w = 2560, h = 3328, mod = "MG") => ({ frameCount: n, codec: "htj2k", width: w, height: h, bitsStored: 16, signed: false, photometric: "MONOCHROME2", modality: mod,
  sourceFingerprint: D, digests: { algorithm: "xxh3-64", frames: Array(n).fill(D) } });
const view = (ex, exId, q, g) => { const { digests, ...v } = ex; return { ...v, codec: "av1", lossy: { q, g, depth: 16 }, exactSeries: exId }; };
const level = (ex) => ({ ...exact("x", ex.frameCount, ex.width / 4, ex.height / 4, ex.modality), resolutionPreview: { levels: 2 } });
function host(kind) {
  const m = {};
  const study = (id, views, withLevel = true, n, w, h, mod) => {
    const ex = exact(id, n, w, h, mod); m[id] = ex;
    if (withLevel) m[`${id}-level`] = level(ex);
    for (const [q, g] of views) m[`${id}-q${q}-g${g}`] = view(ex, id, q, g);
  };
  if (kind === "one") study("dbt_one_view", [[8, 1]]);
  if (kind === "dozen") {
    study("dbt_one_view", [[8, 1]]);
    study("dbt_four_views", [[8, 1], [8, 16], [24, 1], [24, 16]]);
    study("us_cine", [[8, 8]], false, 64, 512, 512, "US");
    m["a_very_long_series_identifier_1.2.840.113619.2.55.3.604688119.868.1234567890.123"] = exact("l", 3, 160, 160, "OT");
    { const ex = exact("missing"); m["orphan_view_of_1.2.840.113619.2.55.3.604688119.868.1234567890.999-q8-g8"] = view(ex, "missing_exact_series_1.2.840.113619.2.55.3.604688119.868.1234567890.999", 8, 8); }
    for (let k = 1; k <= 7; k++) study(`dbt_case_${String(k).padStart(2, "0")}`, k % 2 ? [[8, 1]] : [[8, 1], [24, 16]], k % 3 !== 0);
  }
  return m;
}
const KIND = { current: "dozen" };
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json", ".wasm": "application/wasm", ".svg": "image/svg+xml" };
const server = http.createServer(async (req, res) => {
  const u = new URL(req.url, "http://x");
  const m = host(KIND.current);
  if (u.pathname === "/series/index.json") {
    if (KIND.current === "error") { res.writeHead(500); return res.end("no"); }
    if (KIND.current === "loading") await new Promise((r) => setTimeout(r, 60000));
    res.writeHead(200, { "content-type": "application/json" }); return res.end(JSON.stringify(Object.keys(m)));
  }
  const mm = /^\/series\/([^/]+)\/metadata$/.exec(u.pathname);
  if (mm) { const v = m[decodeURIComponent(mm[1])]; if (!v) { res.writeHead(404); return res.end(); } res.writeHead(200, { "content-type": "application/json" }); return res.end(JSON.stringify(v)); }
  let f = u.pathname === "/" ? (u.searchParams.has("series") ? "client/viewer/index.html" : "client/viewer/list.html") : u.pathname.slice(1);
  f = path.join(TREE, f);
  if (!existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": types[path.extname(f)] ?? "application/octet-stream" }); res.end(readFileSync(f));
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch();
const lines = [];
const say = (s) => { lines.push(s); console.log(s); };
let fails = 0;
const check = (ok, what) => { if (!ok) fails++; say(`${ok ? "ok  " : "FAIL"} ${what}`); };

const SIZES = [[320, 640, true], [360, 740, true], [412, 915, true], [740, 360, true], [915, 412, true], [1200, 800, false]];
async function page(w, h, touch) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: touch, isMobile: touch, deviceScaleFactor: 1 });
  return [ctx, await ctx.newPage()];
}
const layout = () => {
  const out = { innerWidth, scrollWidth: document.documentElement.scrollWidth, cut: [], links: [], overlaps: [], invisible: [] };
  const vis = (el) => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.visibility !== "hidden" && cs.display !== "none"; };
  for (const el of document.querySelectorAll("td, a, label, #extras")) {
    if (!vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow !== "visible") out.cut.push(el.textContent.slice(0, 40));
    if (r.right > innerWidth + 0.5 || r.left < -0.5) out.cut.push(`off-screen: ${el.tagName} ${el.textContent.slice(0, 40)} ${r.left.toFixed(0)}..${r.right.toFixed(0)}`);
  }
  for (const td of document.querySelectorAll("td")) {
    if (!vis(td)) continue;
    const t = td.textContent.trim();
    if (t && !td.innerText.trim()) out.invisible.push(t.slice(0, 40));
    const cs = getComputedStyle(td);
    if (t && (cs.color === cs.backgroundColor || parseFloat(cs.fontSize) === 0) && !td.querySelector("a")) out.invisible.push(`zero/clear: ${t.slice(0, 40)}`);
  }
  const targets = [...document.querySelectorAll("a, label")].filter(vis);
  for (const a of targets) {
    const rs = [...a.getClientRects()];
    const r = a.getBoundingClientRect();
    out.links.push({ tag: a.tagName, text: a.textContent.slice(0, 50), h: +r.height.toFixed(1), w: +r.width.toFixed(1), lines: rs.length, top: +r.top.toFixed(1), left: +r.left.toFixed(1) });
  }
  for (let i = 0; i < targets.length; i++) for (let j = i + 1; j < targets.length; j++) {
    const A = targets[i].getBoundingClientRect(), B = targets[j].getBoundingClientRect();
    const gx = Math.max(B.left - A.right, A.left - B.right), gy = Math.max(B.top - A.bottom, A.top - B.bottom);
    const gap = Math.max(gx, gy);
    if (gap < 4 && !(targets[i].contains(targets[j]) || targets[j].contains(targets[i]))) out.overlaps.push(`${targets[i].textContent.slice(0, 30)} | ${targets[j].textContent.slice(0, 30)} gap ${gap.toFixed(1)}`);
  }
  return out;
};

for (const kind of ["dozen", "one", "error", "loading"]) {
  KIND.current = kind;
  for (const [w, h, touch] of SIZES) {
    const [ctx, p] = await page(w, h, touch);
    const errors = []; p.on("pageerror", (e) => errors.push(e.message));
    await p.goto(`${base}/`, { waitUntil: kind === "loading" ? "domcontentloaded" : "load" });
    if (kind === "loading") await p.waitForTimeout(500); else await p.waitForFunction(() => !document.body.textContent.includes("loading…"), null, { timeout: 10000 });
    const L = await p.evaluate(layout);
    await p.screenshot({ path: `${OUT}/${LABEL}-list-${kind}-${w}x${h}.png`, fullPage: true });
    const tag = `${kind} ${w}x${h}`;
    check(L.scrollWidth <= L.innerWidth, `${tag}: no sideways scroll (${L.scrollWidth} <= ${L.innerWidth})`);
    check(L.cut.length === 0, `${tag}: no text cut or off screen ${JSON.stringify(L.cut)}`);
    check(L.invisible.length === 0, `${tag}: no text invisible ${JSON.stringify(L.invisible)}`);
    if (touch) {
      const small = L.links.filter((l) => l.h < 40);
      check(small.length === 0, `${tag}: every link and checkbox label 40 px or more high ${JSON.stringify(small.map((l) => `${l.tag} "${l.text}" ${l.w}x${l.h}${l.lines > 1 ? ` in ${l.lines} lines` : ""}`))}`);
      check(L.overlaps.length === 0, `${tag}: targets 4 px or more apart ${JSON.stringify(L.overlaps.slice(0, 8))}${L.overlaps.length > 8 ? ` +${L.overlaps.length - 8}` : ""}`);
    }
    check(errors.length === 0, `${tag}: no page error ${JSON.stringify(errors)}`);
    writeFileSync(`${OUT}/${LABEL}-layout-${kind}-${w}x${h}.json`, JSON.stringify(L, null, 1));
    await ctx.close();
  }
}

// The checkboxes: links, reload, the way back carry what is on, and nothing else of the address.
KIND.current = "dozen";
{
  const [ctx, p] = await page(412, 915, true);
  await p.goto(`${base}/?foo=bar&delivery=exact&strip=0&metrics=1`);
  await p.waitForSelector("#extras:not([hidden])");
  const hrefs = () => p.$$eval("#series a", (as) => as.map((a) => a.getAttribute("href")));
  const boxes = () => p.$$eval("#extras input", (bs) => bs.map((b) => `${b.name}=${b.checked}`).join(","));
  check((await boxes()) === "strip=false,metrics=true,overlay=false", `from ?foo=bar&delivery=exact&strip=0&metrics=1 the boxes read ${await boxes()}`);
  let hs = await hrefs();
  check(hs.length > 0 && hs.every((h) => h.endsWith("&metrics=1") && !h.includes("foo") && !h.includes("strip")), `every link carries metrics=1 alone of the address (${hs.length} links; first ${hs[0]})`);
  await p.tap("input[name=strip]"); await p.tap("input[name=overlay]");
  check(p.url().endsWith("/?strip=1&metrics=1&overlay=1"), `after ticking strip and overlay the address is ${p.url().replace(base, "")}`);
  hs = await hrefs();
  check(hs.every((h) => h.endsWith("&strip=1&metrics=1&overlay=1")), `every link carries all three (${hs[0]})`);
  await p.reload(); await p.waitForSelector("#extras:not([hidden])");
  check((await boxes()) === "strip=true,metrics=true,overlay=true", `a reload keeps them: ${await boxes()}`);
  for (const n of ["strip", "metrics", "overlay"]) await p.tap(`input[name=${n}]`);
  hs = await hrefs();
  check(p.url() === `${base}/`, `with none on the address is ${p.url().replace(base, "")}`);
  check(hs.every((h) => /^\/\?series=[^&]+(&delivery=(exact|level))?$/.test(h)), `with none on every link is as before (${hs.slice(0, 3).join(" ")})`);
  writeFileSync(`${OUT}/${LABEL}-hrefs-none.txt`, hs.join("\n") + "\n");
  // The way back from the viewer.
  await p.goto(`${base}/?series=dbt_one_view-q8-g1&strip=1&overlay=1&foo=bar&metrics=0`);
  await p.waitForTimeout(1500);
  const back = await p.$eval("#list", (a) => ({ href: a.getAttribute("href"), hidden: a.hidden, label: a.ariaLabel, box: a.getBoundingClientRect().toJSON() }));
  check(back.href === "/?strip=1&overlay=1", `the viewer's way back is ${back.href}`);
  await p.goto(`${base}/?series=dbt_one_view-q8-g1`);
  await p.waitForTimeout(1000);
  check((await p.$eval("#list", (a) => a.getAttribute("href"))) === "/", `with none on, the way back is /`);
  await ctx.close();
}
writeFileSync(`${OUT}/${LABEL}-probe.txt`, lines.join("\n") + `\n${fails} failures\n`);
console.log(`${fails} failures`);
await browser.close(); server.close();
