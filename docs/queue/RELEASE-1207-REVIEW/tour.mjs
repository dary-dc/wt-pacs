// RELEASE-1207-REVIEW: RELEASE-1204-REVIEW's tour of one running host, plus the counts against the panel's controls (PHONE-SCREEN-DEFECTS).
//   node tour.mjs URL SET [--phone] [--out DIR] [--reports on|off]     SET: dbts_b1 or usb_cine; the first AV1 view in its row is opened.
// One line a claim, "ok:" or "FAIL:"; "note:" only recorded. Exit 1 on any FAIL.
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
const [URL0, SET] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const PHONE = process.argv.includes("--phone"), OUT = arg("--out", "."), REPORTS = arg("--reports", "on");
mkdirSync(OUT, { recursive: true });
const tag = `${SET}-${PHONE ? "phone" : "desktop"}-reports-${REPORTS}`;
const fails = [];
const say = (ok, what) => { console.log(`${ok ? "ok" : "FAIL"}: [${tag}] ${what}`); if (!ok) fails.push(what); };
const note = (what) => console.log(`note: [${tag}] ${what}`);
const pw = createRequire(import.meta.url)("playwright");
const browser = await pw.chromium.launch({ args: ["--enable-unsafe-swiftshader"] });
const ctx = await browser.newContext(PHONE ? { ...pw.devices["Pixel 7"], acceptDownloads: true } : { viewport: { width: 1366, height: 768 }, acceptDownloads: true });
const tab = await ctx.newPage();
const errors = [];
tab.on("console", (m) => m.type() === "error" && errors.push(m.text()));
tab.on("pageerror", (e) => errors.push(`pageerror ${e}`));
const cdp = PHONE ? await ctx.newCDPSession(tab) : null;
const settle = (ms = 700) => tab.waitForTimeout(ms);
const shot = (n) => tab.screenshot({ path: `${OUT}/${tag}-${n}.png` });
const txt = (sel) => tab.evaluate((s) => document.querySelector(s)?.textContent ?? null, sel);
const current = () => tab.evaluate(() => Number(document.getElementById("slice").value));
const quality = () => tab.evaluate(() => { const q = document.getElementById("quality"); return q.hidden ? "hidden" : q.className; });
const inScreen = (sel) => tab.evaluate((s) => { const e = document.querySelector(s); if (!e || e.hidden) return null; const r = e.getBoundingClientRect(); if (!r.width) return null;
  return { w: Math.round(r.width), h: Math.round(r.height), inside: r.left >= -0.5 && r.top >= -0.5 && r.right <= innerWidth + 0.5 && r.bottom <= innerHeight + 0.5 }; }, sel);
const touch = async (type, pts) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([x, y], id) => ({ x, y, id })) });
const swipe = async (x, y0, y1, steps = 12) => { await touch("touchStart", [[x, y0]]); for (let k = 1; k <= steps; k++) { await touch("touchMove", [[x, y0 + ((y1 - y0) * k) / steps]]); await tab.waitForTimeout(16); } await touch("touchEnd", []); };
const tapAt = async (x, y) => { await touch("touchStart", [[x, y]]); await tab.waitForTimeout(60); await touch("touchEnd", []); };
const centre = async () => tab.evaluate(() => { const r = document.getElementById("view").getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; });

// 1. The list.
await tab.goto(URL0);
await tab.waitForFunction(() => document.querySelectorAll("#series a").length > 0, null, { timeout: 30000 });
const rows = await tab.$$eval("#series tr", (t) => t.map((r) => r.innerText.replace(/\s+/g, " ").trim()));
say(rows.some((r) => r.startsWith(SET)), `the list names ${SET}: ${JSON.stringify(rows)}`);
const boxes = await tab.$$eval("#extras input", (b) => b.map((e) => e.name));
say(["strip", "metrics", "overlay"].every((k) => boxes.includes(k)), `the list's checkboxes: ${boxes}`);
if (PHONE) {
  const small = await tab.$$eval("#series a, #extras label", (as) => as.map((a) => { const r = a.getBoundingClientRect(); return [a.textContent.trim(), Math.round(r.height), Math.round(r.right)]; }).filter(([, h, r]) => h < 40 || r > innerWidth));
  say(small.length === 0, `every link and checkbox 40 px high and inside the screen${small.length ? ": " + JSON.stringify(small) : ""}`);
}
await tab.check("#extras input[name=strip]");
await tab.check("#extras input[name=metrics]");
const href = await tab.evaluate((s) => [...document.querySelectorAll("#series tr")].find((r) => r.innerText.trim().startsWith(s)).querySelector("a[href*='-q']").href, SET);
say(/strip=1/.test(href) && /metrics=1/.test(href), `the view's link carries the boxes: ${href.replace(/^.*\//, "/")}`);
await shot("list");

// 2. The first picture.
const t0 = Date.now();
await tab.goto(href);
await tab.waitForFunction(() => !document.getElementById("quality").hidden, null, { timeout: 90000 });
const first = Date.now() - t0;
say(true, `first picture labelled in ${first} ms (wall clock, loopback): "${(await txt("#quality")).trim()}"`);
const filled = await tab.waitForFunction(() => /fill \d+ ms/.test(document.getElementById("status").textContent), null, { timeout: 180000 }).then(() => true, () => false);
const st = await txt("#status");
say(filled, `filled: ${st.match(/fill \d+ ms/)?.[0] ?? st.slice(0, 160)}`);
const n = await tab.evaluate(() => Number(document.getElementById("slice").max) + 1);
if (PHONE) {
  const tap = await tab.evaluate(() => document.body.classList.contains("tap"));
  say(tap, "a touch screen gets the tap page");
  const bar = await tab.evaluate(() => getComputedStyle(document.getElementById("bar")).display);
  say(bar === "none", `the panel is hidden before a tap (${bar})`);
  const v = await inScreen("#view");
  say(v && v.h >= 0.8 * (await tab.evaluate(() => innerHeight)), `the picture takes the screen: ${JSON.stringify(v)}`);
  say(/^1 \/ \d+/.test(await txt("#number")), `the slice's number over the picture: "${await txt("#number")}"`);
  const counts = await inScreen("#counts");
  say(counts?.inside, `the strip's counts seen with the strip: "${(await txt("#counts"))?.trim()}" ${JSON.stringify(counts)}`);
}
await shot("first");

// 3. Stepping.
const [cx, cy] = await centre();
const before = await current();
if (PHONE) { await swipe(cx, cy - 100, cy + 100); } else { await tab.mouse.move(cx, cy); for (let k = 0; k < 5; k++) { await tab.mouse.wheel(0, 120); await tab.waitForTimeout(60); } }
await settle();
const after = await current();
say(after !== before, `${PHONE ? "a finger's 200 px" : "five wheel notches"} stepped ${before} -> ${after}`);
if (PHONE) say((await txt("#number")).startsWith(`${after + 1} /`), `the number follows: "${await txt("#number")}"`);
else { await tab.keyboard.press("ArrowDown"); await settle(300); say((await current()) !== after, `the arrow key steps to ${await current()}`); }
say(!(await tab.evaluate(() => document.getElementById("bar").classList.contains("shown"))), "a scroll does not bring the panel");

// 4. The panel (phone) and its controls.
if (PHONE) {
  await tapAt(cx, cy);
  await settle(400);
  say(await tab.evaluate(() => document.getElementById("bar").classList.contains("shown")), "a tap brings the panel");
  for (const sel of ["#list", "#cine", "#lossless", "#full", "#finger", "#report"]) {
    const b = await inScreen(sel);
    if (b === null) note(`${sel} not shown`); else say(b.inside && b.h >= 40 && b.w >= 40, `${sel} reachable: ${JSON.stringify(b)}`);
  }
  const hit = await tab.evaluate(() => { const c = document.getElementById("counts"); if (!c || c.hidden || !c.clientHeight) return null; const a = c.getBoundingClientRect();
    return [...document.querySelectorAll("#bar button, #bar a, #bar input, #ask button")].filter((e) => e.offsetParent).map((e) => [e.id || e.textContent.trim(), e.getBoundingClientRect()])
      .filter(([, b]) => b.left < a.right && b.right > a.left && b.top < a.bottom && b.bottom > a.top).map(([k]) => k); });
  if (hit === null) note("no counts row shown"); else say(hit.length === 0, `the counts cover no control of the panel${hit.length ? ": " + JSON.stringify(hit) : ""}`);
  await shot("panel");
  await tab.waitForTimeout(5600);
  say(!(await tab.evaluate(() => document.getElementById("bar").classList.contains("shown"))), "the panel goes after 5 s untouched");
}

// 5. Lossless on request.
const showPanel = async () => { if (PHONE && !(await tab.evaluate(() => document.getElementById("bar").classList.contains("shown")))) { await tapAt(cx, cy); await settle(300); } };
await showPanel();
const lossless = await inScreen("#lossless");
if (lossless) {
  if (PHONE) { const b = await tab.$("#lossless"); const r = await b.boundingBox(); await tapAt(r.x + r.width / 2, r.y + r.height / 2); } else await tab.keyboard.press("l");
  const ok = await tab.waitForFunction(() => document.getElementById("quality").className === "lossless", null, { timeout: 60000 }).then(() => true, () => false);
  say(ok, `lossless asked: "${(await txt("#quality")).trim()}"`);
  const at = await current();
  if (PHONE) await swipe(cx, cy - 40, cy + 40, 6); else await tab.keyboard.press("ArrowDown");
  await settle(500);
  if (PHONE) await swipe(cx, cy + 40, cy - 40, 6); else await tab.keyboard.press("ArrowUp");
  await settle(1500);
  say((await current()) === at && (await quality()) === "lossless", `away and back to slice ${at}: still lossless (${await quality()}, at ${await current()})`);
} else note("no lossless button on this series");

// 6. Cine.
await showPanel();
if (await inScreen("#cine")) {
  const s0 = await current();
  if (PHONE) { const r = await (await tab.$("#cine")).boundingBox(); await tapAt(r.x + r.width / 2, r.y + r.height / 2); } else await tab.click("#cine");
  await tab.waitForTimeout(1500);
  const s1 = await current();
  say(s1 !== s0, `cine plays: ${s0} -> ${s1}; the button "${(await txt("#cine")).trim()}"`);
  await showPanel();
  if (PHONE) { const r = await (await tab.$("#cine")).boundingBox(); await tapAt(r.x + r.width / 2, r.y + r.height / 2); } else await tab.click("#cine");
  await settle(400);
  const s2 = await current(); await tab.waitForTimeout(800);
  say((await current()) === s2, `cine stops at ${s2}`);
}

// 7. Full screen.
await showPanel();
const full = await inScreen("#full");
if (full) {
  if (PHONE) { const r = await (await tab.$("#full")).boundingBox(); await tapAt(r.x + r.width / 2, r.y + r.height / 2); } else { await tab.mouse.click(cx, cy); await tab.keyboard.press("f"); }
  const inFull = await tab.waitForFunction(() => Boolean(document.fullscreenElement), null, { timeout: 5000 }).then(() => true, () => false);
  say(inFull, "full screen entered");
  await shot("full");
  if (!PHONE) { await tab.keyboard.press("f"); } else await tab.evaluate(() => document.fullscreenElement && document.exitFullscreen());
  await settle(400);
  say(!(await tab.evaluate(() => Boolean(document.fullscreenElement))), "full screen left");
} else note("no full-screen control");

// 8. The report.
const ask = await inScreen("#ask");
const reportBtn = await tab.evaluate(() => !document.getElementById("report").hidden);
note(`report question shown ${Boolean(ask)}; report button ${reportBtn}`);
if (REPORTS === "off") say(!ask, "reports off: no question");
const v = await tab.evaluate(() => fetch("/visit-report").then((r) => r.status));
say(REPORTS === "on" ? v === 204 : v === 404, `GET /visit-report answers ${v}`);
const touchNote = errors.filter((e) => /cancel a touchend/.test(e));
if (touchNote.length) note(`${touchNote.length} console errors "Ignored attempt to cancel a touchend event with cancelable=false"`);
const real = errors.filter((e) => !(REPORTS === "off" && /404/.test(e)) && !/cancel a touchend/.test(e));
say(real.length === 0, `console errors: ${JSON.stringify(errors.slice(0, 5))}`);
await shot("end");
await browser.close();
console.log(`${fails.length ? "FAILED" : "PASSED"} [${tag}] ${fails.length} fails`);
process.exit(fails.length ? 1 : 0);
