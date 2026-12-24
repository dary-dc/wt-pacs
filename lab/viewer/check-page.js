/** The page check's in-page half: the protocol where the controller is, the cine, the readbacks, and what reached the page. client/viewer/check.mjs */
import { presetOf } from "../../client/view/presets.js";

/** The telemetry panel once a poll after the fill can say the network's speed, or as it stands after 3 s. */
async function telemetryShown() {
  const panel = document.getElementById("telemetry");
  for (let t0 = performance.now(); performance.now() - t0 < 3000 && !/network: (idle|\d)/.test(panel.textContent);) await new Promise((r) => setTimeout(r, 50));
  return panel.textContent;
}

/** The strip's counts in full words once nothing is on the way, or as they stand after 3 s; whether its line holds a drawn pixel; and whether it covers the picture. */
async function stripShown() {
  const line = document.getElementById("strip");
  for (let t0 = performance.now(); performance.now() - t0 < 3000 && !/· 0 on the way/.test(line.title);) await new Promise((r) => setTimeout(r, 50));
  const drawn = line.width > 0 && line.getContext("2d").getImageData(0, 0, line.width, line.height).data.some((v, i) => i % 4 === 3 && v > 0);
  const [l, v, b] = ["strip", "view", "bar"].map((id) => document.getElementById(id).getBoundingClientRect());
  return { text: line.title, counts: document.getElementById("counts").textContent, hidden: line.hidden, drawn, height: l.height, clear: l.top >= v.bottom && l.bottom <= b.top };
}

/** Every frame on the device once the keep part has run, or as many as are after 30 s. */
async function allOnDevice(n, check) {
  let k = await check("onDevice");
  for (const t0 = performance.now(); k < n && performance.now() - t0 < 30000; k = await check("onDevice")) await new Promise((r) => setTimeout(r, 50));
  return k;
}

/**
 * `check(phase, args)` runs a phase of lab/viewer/check-view.js beside the controller; `fill`, the frames the preset has the view decode;
 * `seen`, the page's own messages, in the worker variant.
 */
export async function run({ q, n, fill, check, errors, report, rendererName, toggleCine, current, seen, close }) {
  const preset = presetOf(q).name;
  // Before the protocol asks anything of the downloader.
  const cache = await check("cache");
  const onDevice = preset === "whole-series" ? await allOnDevice(n, check) : undefined;
  const out = { n, preset, fill, onDevice, cache, ...(await check("protocol", { n, onDemand: preset === "on-demand" })), errors: [...errors], renderer: rendererName,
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

  Object.assign(out, await check("readbacks"));
  if (seen) out.page = seen;
  if (q.get("telemetry") === "1") out.telemetry = await telemetryShown();
  if (q.get("strip") === "1") out.strip = await stripShown();
  close();
  report(out);
}
