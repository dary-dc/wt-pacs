// RELEASE-NEXT: the parts of claude/release-next tried together on one running host (the deploy image, EVERY_SERIES=1).
//   NODE_PATH=$(npm root -g) node together.mjs URL VIEW_ID [--reports on|off] [--out DIR]
// URL the host's page (http://127.0.0.1:8765/); VIEW_ID an AV1 view the list links (dbts_b1-q8-g1).
// Prints one line a claim, "ok:" or "FAIL:", and exits 1 on any FAIL.
import { createRequire } from "node:module";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const [URL0, VIEW] = process.argv.slice(2);
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const REPORTS = arg("--reports", "on");
const OUT = arg("--out", ".");
mkdirSync(OUT, { recursive: true });
const failures = [];
const say = (ok, what) => { console.log(`${ok ? "ok" : "FAIL"}: ${what}`); if (!ok) failures.push(what); };
const playwright = createRequire(import.meta.url)("playwright");
const browser = await playwright.chromium.launch({ args: ["--enable-unsafe-swiftshader"] });

const frameOf = (tab) => tab.evaluate(() => Number(document.getElementById("status").textContent.match(/frame (\d+) of/)?.[1] ?? 0) - 1);
/** A view's first paint: its quality label shown (the status line's "first picture" counts exact frames only). */
const waitPicture = (tab) => tab.waitForFunction(() => !document.getElementById("quality").hidden, null, { timeout: 60000 });
/** Every quality label painted, with the frame it was painted on. */
const watchLabels = (tab) => tab.evaluate(() => {
  window.__labels = [];
  const q = document.getElementById("quality");
  new MutationObserver(() => {
    const f = Number(document.getElementById("status").textContent.match(/frame (\d+) of/)?.[1] ?? 0) - 1;
    window.__labels.push({ f, cls: q.className, hidden: q.hidden });
  }).observe(q, { attributes: true, childList: true, characterData: true, subtree: true });
});

/** Every frame the view worker reports painted, its index and quality, as the page receives it. */
const recordShown = () => {
  window.__shown = [];
  const Native = globalThis.Worker;
  globalThis.Worker = class extends Native {
    constructor(...a) {
      super(...a);
      this.addEventListener("message", ({ data }) => {
        if (data?.kind === "event" && data.type === "shown") window.__shown.push({ i: data.i, quality: data.quality ?? null });
      });
    }
  };
};

async function desktop() {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, acceptDownloads: true });
  await ctx.addInitScript(recordShown);
  const tab = await ctx.newPage();
  const consoleErrors = [];
  tab.on("console", (m) => m.type() === "error" && consoleErrors.push(m.text()));
  tab.on("pageerror", (e) => consoleErrors.push(String(e)));

  // 1. The list, as a visitor meets it at `/`.
  await tab.goto(URL0);
  await tab.waitForFunction(() => document.querySelectorAll("#series a").length > 0, null, { timeout: 20000 });
  const rows = await tab.$$eval("#series tr", (trs) => trs.map((tr) => tr.textContent.replace(/\s+/g, " ").trim()));
  say(rows.length > 0, `the list at / shows ${rows.length} rows: ${rows.join(" | ")}`);
  const link = await tab.$(`#series a[href="/?series=${VIEW}"]`);
  say(!!link, `the list links ${VIEW}`);
  await link.click();
  await tab.waitForURL(`**/?series=${VIEW}`);
  await waitPicture(tab);

  // 2. Defaults met from the list: strip off, metrics off, the way back shown, the report button there.
  const d = await tab.evaluate(() => ({
    strip: document.getElementById("strip").hidden, counts: document.getElementById("counts").hidden,
    metrics: document.getElementById("metrics").hidden, list: document.getElementById("list").hidden,
    report: document.getElementById("report").hidden, sending: document.getElementById("sending").hidden,
  }));
  say(d.strip && d.counts && d.metrics, `opened from the list, the strip, its counts and the metrics are off (${JSON.stringify(d)})`);
  say(!d.list, "the way back to the list is shown");
  await tab.waitForTimeout(1500);
  const ask = await tab.evaluate(() => !document.getElementById("ask").hidden);
  say(REPORTS === "on" ? ask : !ask, `reports ${REPORTS}: the ask after the first picture is ${ask ? "shown" : "not shown"}`);
  const offered = await tab.evaluate(() => fetch("/visit-report", { cache: "no-store" }).then((r) => r.status));
  say(REPORTS === "on" ? offered === 204 : offered !== 204, `GET /visit-report answers ${offered}`);
  if (ask) await tab.click("#ask-send");

  // 3. The strip turned on, beside the report button, on the same view.
  await tab.goto(`${URL0}?series=${VIEW}&strip=1`);
  await waitPicture(tab);
  await tab.waitForFunction(() => / of \d+$/.test(document.getElementById("strip").title), null, { timeout: 30000 });
  await watchLabels(tab);
  const bar = await tab.evaluate(() => {
    const r = (id) => document.getElementById(id).getBoundingClientRect();
    const [counts, status, report, view, strip, barBox] = ["counts", "status", "report", "view", "strip", "bar"].map(r);
    return { counts: [counts.left, counts.right], status: [status.left, status.right], report: [report.left, report.right], barTop: barBox.top,
      stripTop: strip.top, stripBottom: strip.bottom, viewBottom: view.bottom, counted: document.getElementById("counts").textContent,
      sendingShown: !document.getElementById("sending").hidden };
  });
  say(bar.counts[1] <= bar.status[0] + 1 && bar.status[1] <= bar.report[0] + 1 && bar.report[1] <= 1280,
    `the bar holds counts, status and report in order without overlap: ${JSON.stringify(bar)}`);
  say(bar.stripBottom <= bar.barTop + 0.5 && bar.viewBottom <= bar.stripTop + 0.5, "the line lies between the picture and the bar");
  say(REPORTS === "on" ? bar.sendingShown : !bar.sendingShown, `the send box is ${bar.sendingShown ? "shown" : "hidden"} (choice made on this device)`);

  // 4. A slice asked lossless, left far and back; its label read at every paint.
  const n = await tab.evaluate(() => Number(document.getElementById("status").textContent.match(/of (\d+)/)[1]));
  await tab.waitForFunction(() => !document.getElementById("lossless").hidden, null, { timeout: 30000 });
  const k = await frameOf(tab);
  await tab.click("#lossless");
  await tab.waitForFunction(() => document.getElementById("quality").className === "lossless", null, { timeout: 60000 });
  say(true, `slice ${k} shown lossless after one press`);
  const cellAt = () => tab.evaluate((i) => {
    const c = document.getElementById("strip");
    return c.title;
  }, k);
  await tab.focus("#view").catch(() => {});
  const away = Math.min(n - 1 - k, 40);
  for (const pace of [120, 0]) {
    for (let s = 0; s < away; s++) { await tab.keyboard.press("ArrowDown"); if (pace) await tab.waitForTimeout(pace); }
    await tab.waitForTimeout(800);
    for (let s = 0; s < away; s++) { await tab.keyboard.press("ArrowUp"); if (pace) await tab.waitForTimeout(pace); }
    await tab.waitForFunction((i) => Number(document.getElementById("status").textContent.match(/frame (\d+) of/)[1]) - 1 === i, k, { timeout: 30000 });
    await tab.waitForFunction(() => document.getElementById("quality").className === "lossless", null, { timeout: 60000 }).catch(() => {});
    const now = await tab.evaluate(() => document.getElementById("quality").className);
    say(now === "lossless", `back on slice ${k} after ${away} slices away at ${pace ? `${pace} ms a step` : "no wait"}: label ${now}`);
  }
  const shown = await tab.evaluate(() => window.__shown);
  const afterPress = shown.slice(shown.findIndex((e) => e.i === k && e.quality === "lossless"));
  const onK = afterPress.filter((e) => e.i === k).map((e) => e.quality);
  say(onK.length > 1 && onK.every((x) => x === "lossless"), `slice ${k} painted ${onK.length} times after it was first shown lossless, each time as: ${[...new Set(onK)].join(",")}`);
  say(true, `paints in all: ${shown.length}; the status line's frame at each label change: ${(await tab.evaluate(() => window.__labels)).filter((l) => l.f === k).map((l) => l.cls).join(",")}`);
  say(true, `strip on slice ${k}: ${await cellAt()}`);

  // 5. The visit report: saved by the button, and its count of presses.
  const [download] = await Promise.all([tab.waitForEvent("download", { timeout: 20000 }), tab.click("#report")]);
  const file = `${OUT}/visit-report.json`;
  await download.saveAs(file);
  const report = JSON.parse(readFileSync(file, "utf8"));
  say(report.losslessPresses === 1, `the saved report counts ${report.losslessPresses} lossless press(es); series ${JSON.stringify(report.series)}`);

  // 6. Back to the list: a hide, so a report is sent when the user chose to.
  await tab.click("#list");
  await tab.waitForURL(URL0);
  await tab.waitForTimeout(1000);
  say(consoleErrors.length === 0, `no console error on the desktop: ${consoleErrors.slice(0, 3).join(" | ")}`);
  await ctx.close();
}

async function phone() {
  const ctx = await browser.newContext(playwright.devices["Pixel 7"]);
  const tab = await ctx.newPage();
  await tab.goto(`${URL0}?series=${VIEW}`);
  await waitPicture(tab);
  await tab.waitForTimeout(1500);
  await tab.screenshot({ path: `${OUT}/phone-strip-off.png` });
  const off = await tab.evaluate(() => ({ width: innerWidth, report: document.getElementById("report").getBoundingClientRect().right,
    status: document.getElementById("status").getBoundingClientRect().width }));
  say(off.report <= off.width, `on a phone, strip off, the report button lies within the screen: ${JSON.stringify(off)}`);
  await tab.goto(`${URL0}?series=${VIEW}&strip=1`);
  await waitPicture(tab);
  await tab.waitForFunction(() => / of \d+$/.test(document.getElementById("strip").title), null, { timeout: 30000 });
  await tab.waitForTimeout(1500);
  await tab.screenshot({ path: `${OUT}/phone-folded.png` });
  const folded = await tab.evaluate(() => {
    const r = (id) => document.getElementById(id).getBoundingClientRect();
    return { width: innerWidth, report: r("report").right, ask: document.getElementById("ask").hidden ? null : r("ask").right, bar: r("bar").height };
  });
  say(folded.report <= folded.width && (folded.ask === null || folded.ask <= folded.width), `on a phone the report button and the ask lie within the screen: ${JSON.stringify(folded)}`);
  if (folded.ask !== null) await tab.tap("#ask-keep");
  await tab.tap("#strip");
  await tab.waitForTimeout(800);
  await tab.screenshot({ path: `${OUT}/phone-unfolded.png` });
  const open = await tab.evaluate(() => {
    const r = (id) => document.getElementById(id).getBoundingClientRect();
    return { width: innerWidth, counts: r("counts").right, report: r("report").right, line: r("strip").bottom, bar: r("bar").top };
  });
  say(open.counts <= open.width && open.report <= open.width && open.line <= open.bar + 0.5, `unfolded on a phone, counts and report within the screen, the line above the bar: ${JSON.stringify(open)}`);
  await ctx.close();
}

try {
  await desktop();
  await phone();
} catch (e) {
  say(false, `stopped: ${e.message.split("\n")[0]}`);
} finally {
  await browser.close();
}
writeFileSync(`${OUT}/together-${REPORTS}.txt`, failures.length ? `FAILED ${failures.length}\n` : "OK\n");
process.exit(failures.length ? 1 : 0);
