// RELEASE-NEXT-REVIEW: a visitor's tour of one running host, blind of RELEASE-NEXT's own probe.
//   NODE_PATH=$(npm root -g) node visitor.mjs URL SET [--phone] [--out DIR] [--reports on|off]
// URL the host's page; SET the study's exact id (dbts_b1, usb_cine): the tour picks its first AV1 view from the list.
// One line a claim, "ok:" or "FAIL:"; "note:" for what is only recorded. Exit 1 on any FAIL.
import { createRequire } from "node:module";
import { mkdirSync, writeFileSync, readFileSync } from "node:fs";

const [URL0, SET] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const PHONE = process.argv.includes("--phone");
const OUT = arg("--out", ".");
const REPORTS = arg("--reports", "on");
mkdirSync(OUT, { recursive: true });
const tag = `${SET}-${PHONE ? "phone" : "desktop"}`;
const fails = [];
const say = (ok, what) => { console.log(`${ok ? "ok" : "FAIL"}: [${tag}] ${what}`); if (!ok) fails.push(what); };
const note = (what) => console.log(`note: [${tag}] ${what}`);
const pw = createRequire(import.meta.url)("playwright");
const browser = await pw.chromium.launch({ args: ["--enable-unsafe-swiftshader"] });
const ctxOpts = PHONE ? { ...pw.devices["Pixel 7"], acceptDownloads: true } : { viewport: { width: 1366, height: 768 }, acceptDownloads: true };
const ctx = await browser.newContext(ctxOpts);
const tab = await ctx.newPage();
const errors = [];
tab.on("console", (m) => m.type() === "error" && errors.push(m.text()));
tab.on("pageerror", (e) => errors.push(`pageerror ${e}`));

const frame = () => tab.evaluate(() => Number(document.getElementById("status").textContent.match(/frame (\d+) of/)?.[1] ?? 0) - 1);
const status = () => tab.evaluate(() => document.getElementById("status").textContent);
const quality = () => tab.evaluate(() => { const q = document.getElementById("quality"); return q.hidden ? "hidden" : q.className; });
const picture = () => tab.waitForFunction(() => /frame \d+ of/.test(document.getElementById("status").textContent) && !document.getElementById("quality").hidden, null, { timeout: 90000 });
const settle = (ms = 600) => tab.waitForTimeout(ms);
const shot = (name) => tab.screenshot({ path: `${OUT}/${tag}-${name}.png` });
const visible = (sel) => tab.evaluate((s) => { const e = document.querySelector(s); if (!e || e.hidden) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.right <= innerWidth + 0.5 && r.bottom <= innerHeight + 0.5 && r.left >= -0.5; }, sel);

// 1. The list.
const t0 = Date.now();
await tab.goto(URL0);
await tab.waitForFunction(() => document.querySelectorAll("#series a").length > 0, null, { timeout: 30000 });
const rows = await tab.$$eval("#series tr", (trs) => trs.map((tr) => tr.innerText.replace(/\s+/g, " ").trim()));
say(rows.length > 0, `the list: ${rows.length} rows`);
for (const r of rows) note(`row: ${r}`);
const href = await tab.evaluate((set) => [...document.querySelectorAll("#series a")].map((a) => a.getAttribute("href")).find((h) => h.includes(`series=${set}-q`)), SET);
say(!!href, `the list links an AV1 view of ${SET}: ${href}`);
await shot("list");
await tab.click(`#series a[href="${href}"]`);
await picture();
const firstMs = Date.now() - t0;
note(`first picture ${firstMs} ms after the list's load began (wall clock, loopback, SwiftShader)`);
await settle(1500);
await shot("opened");
const def = await tab.evaluate(() => Object.fromEntries(["strip", "counts", "metrics", "list", "report", "ask", "sending", "finger", "lossless", "slice"].map((id) => [id, document.getElementById(id)?.hidden])));
note(`opened, hidden: ${JSON.stringify(def)}`);
say(def.strip && def.counts && def.metrics, "strip, counts and metrics off by default");
say(!def.list, "the way back to the list shown");
say(await visible("#report"), "the report button on screen");
say(PHONE ? !def.finger : true, `the finger button ${def.finger ? "hidden" : "shown"} (${PHONE ? "touch" : "no touch"})`);
say(REPORTS === "on" ? !def.ask : def.ask, `reports ${REPORTS}: the ask ${def.ask ? "not shown" : "shown"}`);
if (!def.ask) { await shot("ask"); say(await visible("#ask-send"), "the ask's Send on screen"); await tab.click("#ask-send"); }
const n = Number((await status()).match(/of (\d+)/)[1]);

// 2. Scroll by wheel (desktop) or finger (phone), then keys.
const box = await tab.locator("#view").boundingBox();
const cx = box.x + box.width / 2, cy = box.y + box.height / 2;
if (!PHONE) {
  await tab.mouse.move(cx, cy);
  for (let k = 0; k < 10; k++) { await tab.mouse.wheel(0, 100); await tab.waitForTimeout(80); }
  await settle();
  say((await frame()) === 10, `10 wheel notches: frame ${await frame()}`);
} else {
  const cdp = await ctx.newCDPSession(tab);
  const touch = (type, pts) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([x, y], id) => ({ x, y, id })) });
  // A slow drag of 160 CSS px down: 20 slices at 8 px a slice.
  await touch("touchStart", [[cx, cy - 100]]);
  for (let k = 1; k <= 20; k++) { await touch("touchMove", [[cx, cy - 100 + k * 8]]); await tab.waitForTimeout(40); }
  await touch("touchEnd", []);
  await settle(1500);
  say((await frame()) === 20, `a finger 160 px down: frame ${await frame()} (20 expected at 8 px a slice)`);
  // A drag back up of 80 px.
  await touch("touchStart", [[cx, cy]]);
  for (let k = 1; k <= 10; k++) { await touch("touchMove", [[cx, cy - k * 8]]); await tab.waitForTimeout(40); }
  await touch("touchEnd", []);
  await settle(1500);
  say((await frame()) === 10, `then 80 px up: frame ${await frame()}`);
  // Pinch out: nothing scrolls.
  const before = await frame();
  await touch("touchStart", [[cx - 40, cy], [cx + 40, cy]]);
  for (let k = 1; k <= 8; k++) { await touch("touchMove", [[cx - 40 - k * 10, cy], [cx + 40 + k * 10, cy]]); await tab.waitForTimeout(30); }
  await touch("touchEnd", []);
  await settle();
  say((await frame()) === before, `a pinch moves no slice (${before} -> ${await frame()})`);
  await shot("pinched");
  await tab.keyboard.press("Escape");
}
await tab.keyboard.press("ArrowDown"); await tab.keyboard.press("ArrowDown"); await tab.keyboard.press("ArrowUp");
await settle();
say((await frame()) === 11, `keys down, down, up: frame ${await frame()}`);
await tab.keyboard.press("End"); await settle(1500);
say((await frame()) === n - 1, `End: frame ${await frame()} of ${n}`);
await tab.keyboard.press("Home"); await settle(1500);
say((await frame()) === 0, `Home: frame ${await frame()}`);

// 3. A slice asked lossless, left and come back to.
await tab.keyboard.press("ArrowDown"); await tab.keyboard.press("ArrowDown"); await tab.keyboard.press("ArrowDown");
await settle(1000);
const losslessShown = await tab.waitForFunction(() => !document.getElementById("lossless").hidden, null, { timeout: 30000 }).then(() => true, () => false);
say(losslessShown, "the lossless button shown");
if (losslessShown) {
  const at = await frame();
  await tab.click("#lossless");
  const got = await tab.waitForFunction(() => document.getElementById("quality").className === "lossless", null, { timeout: 30000 }).then(() => true, () => false);
  say(got, `slice ${at}: lossless after one press (${await quality()})`);
  await shot("lossless");
  const hiddenAfter = await tab.evaluate(() => document.getElementById("lossless").hidden);
  say(hiddenAfter, "the lossless button gone on a lossless slice (no way back to the view)");
  for (let k = 0; k < 15; k++) { await tab.keyboard.press("ArrowDown"); await tab.waitForTimeout(60); }
  await settle(800);
  note(`15 away: frame ${await frame()}, ${await quality()}`);
  for (let k = 0; k < 15; k++) { await tab.keyboard.press("ArrowUp"); await tab.waitForTimeout(60); }
  const back = await tab.waitForFunction(() => document.getElementById("quality").className === "lossless", null, { timeout: 30000 }).then(() => true, () => false);
  say(back && (await frame()) === at, `back at slice ${await frame()}: ${await quality()}`);
}

// 4. The strip on.
await tab.goto(`${URL0}${href}&strip=1`.replace("/?", "?").replace(/^(https?:\/\/[^/]+)\?/, "$1/?"));
await picture();
await settle(2500);
await shot("strip");
const s = await tab.evaluate(() => ({ strip: document.getElementById("strip").hidden, counts: document.getElementById("counts").hidden, counts_text: document.getElementById("counts").textContent }));
say(!s.strip && !s.counts, `?strip=1: the line and counts shown (${s.counts_text})`);
say(await visible("#report"), "with the strip on, the report button on screen");
say(await visible("#cine"), "with the strip on, the cine button on screen");

// 5. Cine for 5 s.
await tab.click("#cine");
await tab.waitForTimeout(5000);
const f1 = await frame();
await tab.click("#cine");
say(f1 > 0, `cine 5 s: reached frame ${f1}`);

// 6. Save the report.
const [dl] = await Promise.all([tab.waitForEvent("download", { timeout: 15000 }), tab.click("#report")]);
const path = `${OUT}/${tag}-report.json`;
await dl.saveAs(path);
const rep = JSON.parse(readFileSync(path, "utf8"));
say(rep.schema === 1 && rep.series?.frames === n, `the saved report: schema ${rep.schema}, ${rep.series?.frames} frames, firstPictureMs ${rep.firstPictureMs}, presses ${rep.losslessPresses}`);
const flat = JSON.stringify(rep);
say(!/patient|study|127\.0\.0\.1|localhost|series=/i.test(flat), "the saved report names no patient, study, address or URL");

// 7. Leave and reopen: the back link, then the same view again.
const backShown = await visible("#list");
say(backShown, "the way back on screen");
if (backShown) {
  await tab.click("#list");
  await tab.waitForFunction(() => document.querySelectorAll("#series a").length > 0, null, { timeout: 30000 });
  await tab.click(`#series a[href="${href}"]`);
  await picture();
  await settle(1500);
  const again = await tab.evaluate(() => !document.getElementById("ask").hidden);
  say(!again, `reopened: the ask not shown again (chosen once)`);
  await shot("reopened");
}
const real = errors.filter((e) => !/visit-report.*404|404.*visit-report|Failed to load resource: the server responded with a status of 404/.test(e));
note(`console errors (all): ${JSON.stringify(errors)}`);
say(real.length === 0, `no console or page error beyond the report probe's 404 (${real.length})`);
await browser.close();
writeFileSync(`${OUT}/${tag}.json`, JSON.stringify({ fails, errors, firstMs }, null, 1));
process.exit(fails.length ? 1 : 0);
