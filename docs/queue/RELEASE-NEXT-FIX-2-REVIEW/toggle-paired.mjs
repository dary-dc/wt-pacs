// The phone bar's height, lossless hidden/shown, with body.paired on and off, on the given index.html (toggle-widths.mjs with `paired`).
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
const pw = createRequire(import.meta.url)("playwright");
const html = readFileSync(process.argv[2], "utf8").replace(/<script[^>]*src=[^>]*><\/script>/g, "").replace(/<link rel="(preload|modulepreload)"[^>]*>/g, "");
const b = await pw.chromium.launch();
for (const w of [320, 360, 375, 390, 393, 412, 430, 1280]) {
  const t = await (await b.newContext({ viewport: { width: w, height: 760 }, hasTouch: w < 600, isMobile: w < 600, deviceScaleFactor: 2 })).newPage();
  await t.setContent(html);
  for (const paired of [false, true]) for (const list of [false, true]) for (const sending of [false, true]) for (const strip of [false, true]) {
    const h = [];
    for (const lossless of [false, true]) {
      h.push(await t.evaluate(([paired, list, sending, strip, lossless]) => {
        document.getElementById("status").textContent = "frame 12 of 50 · ts · 50 received · 3 exact · 47 not exact · htj2k · WebGL2 · fill 1.2 s";
        document.getElementById("list").hidden = !list;
        document.getElementById("sending").hidden = !sending;
        const l = document.getElementById("lossless"); l.hidden = !lossless;
        const f = document.getElementById("finger"); f.hidden = false; f.textContent = "finger: slices";
        const c = document.getElementById("counts"); c.hidden = !strip; c.innerHTML = strip ? "<span>12 kept</span><span>3 decoded</span><span>5 awaited</span>" : "";
        document.body.classList.toggle("strip", strip);
        document.body.classList.toggle("paired", paired);
        const bar = document.getElementById("bar").getBoundingClientRect();
        const off = [...document.getElementById("bar").children].filter((e) => getComputedStyle(e).display !== "none" && e.checkVisibility({ visibilityProperty: true })).filter((e) => e.getBoundingClientRect().right > innerWidth + 0.5).map((e) => e.id);
        const seen = l.checkVisibility({ visibilityProperty: true });
        return `${Math.round(bar.height)}${off.length ? "(off:" + off + ")" : ""}${lossless === seen ? "" : "(SEEN=" + seen + ")"}`;
      }, [paired, list, sending, strip, lossless]));
    }
    console.log(`${w} paired=${+paired} list=${+list} send=${+sending} strip=${+strip}: bar px lossless hidden/shown = ${h.join(" / ")}${h[0] !== h[1] ? "  <-- CHANGES" : ""}`);
  }
}
await b.close();
