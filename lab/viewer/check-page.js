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

/** `check(phase, args)` runs a phase of client/view/check.js beside the controller; `seen`, the page's own messages, in the worker variant. */
export async function run({ q, n, check, errors, report, rendererName, toggleCine, current, seen, close }) {
  if (q.get("check") === "lost") {
    const lost = await check("loseContext");
    for (let t0 = performance.now(); performance.now() - t0 < 2000 && !errors.some((e) => e.includes("painter"));) await new Promise((r) => setTimeout(r, 20));
    const status = document.getElementById("status").textContent;
    const after = await check("readbacks", { n });
    const restored = document.getElementById("status").textContent;
    close();
    return report({ lost, errors: [...errors], status, restored, ...after });
  }
  // Before the protocol asks anything of the downloader.
  const cache = await check("cache");
  const out = { n, cache, ...(await check("protocol", { n, onDemand: q.get("preset") === "on-demand" })), errors: [...errors], renderer: rendererName,
    status: document.getElementById("status").textContent,
    // A hosted image names its code under the build key (deploy/README.md §The client under its key): read without it.
    preloaded: performance.getEntriesByType("resource").filter((e) => e.initiatorType === "link").map((e) => new URL(e.name).pathname.replace(/^\/client\/[0-9a-f]{16}\//, "/client/")) };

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
  if (seen) out.page = seen;
  if (q.get("telemetry") === "1") out.telemetry = await telemetryShown();
  if (q.get("strip") === "1") out.strip = await stripShown(out.asked ?? n);
  close();
  report(out);
}
