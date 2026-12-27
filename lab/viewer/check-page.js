/** The page check's in-page half: the protocol where the controller is, the cine, the readbacks, and what reached the page. client/viewer/check.mjs */

/** The telemetry panel once a poll after the fill can say the network's speed, or as it stands after 3 s. */
async function telemetryShown() {
  const panel = document.getElementById("telemetry");
  for (let t0 = performance.now(); performance.now() - t0 < 3000 && !/network: (idle|\d)/.test(panel.textContent);) await new Promise((r) => setTimeout(r, 50));
  return panel.textContent;
}

/** The strip's counts in full words once `ready` frames show ready, or as they stand after 3 s; whether its line holds a drawn pixel; and whether it covers the picture. */
async function stripShown(ready) {
  const line = document.getElementById("strip");
  // The line polls a frame at a time: a title from before the last steps also reads "0 on the way".
  for (let t0 = performance.now(); performance.now() - t0 < 3000 && !line.title.startsWith(`${ready} ready to show ·`);) await new Promise((r) => setTimeout(r, 50));
  const drawn = line.width > 0 && line.getContext("2d").getImageData(0, 0, line.width, line.height).data.some((v, i) => i % 4 === 3 && v > 0);
  const [l, v, b] = ["strip", "view", "bar"].map((id) => document.getElementById(id).getBoundingClientRect());
  return { text: line.title, counts: document.getElementById("counts").textContent, hidden: line.hidden, drawn, height: l.height, clear: l.top >= v.bottom && l.bottom <= b.top };
}

/** What the page's canvas shows, as a digest of its RGBA rows top-down, or why it cannot be read (a transferred canvas). */
async function shownOnPage() {
  const v = document.getElementById("view");
  try {
    const c = new OffscreenCanvas(v.width, v.height).getContext("2d");
    c.drawImage(await createImageBitmap(v), 0, 0);
    const digest = await crypto.subtle.digest("SHA-256", c.getImageData(0, 0, v.width, v.height).data);
    return { size: `${v.width}x${v.height}`, sha256: [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("") };
  } catch (e) {
    return { error: String(e?.message ?? e) };
  }
}

/** `check(phase, args)` runs a phase of client/view/check.js beside the controller; `seen`, the page's own messages, in the worker variant. */
export async function run({ q, n, check, errors, report, rendererName, toggleCine, current, seen, close }) {
  // Before the protocol asks anything of the downloader.
  const cache = await check("cache");
  const out = { n, cache, ...(await check("protocol", { n, onDemand: q.get("preset") === "on-demand" })), errors: [...errors], renderer: rendererName,
    status: document.getElementById("status").textContent,
    preloaded: performance.getEntriesByType("resource").filter((e) => e.initiatorType === "link").map((e) => new URL(e.name).pathname) };

  if (q.get("check") === "cine") {
    const shown = new Set();
    toggleCine();
    const t0 = performance.now();
    while (performance.now() - t0 < 1500) {
      shown.add(current());
      await new Promise((r) => setTimeout(r, 5));
    }
    toggleCine();
    out.cine = shown.size;
  }

  Object.assign(out, await check("readbacks", { n }));
  out.shown = await shownOnPage();
  if (seen) out.page = seen;
  if (q.get("telemetry") === "1") out.telemetry = await telemetryShown();
  if (q.get("strip") === "1") out.strip = await stripShown(out.asked ?? n);
  close();
  report(out);
}
