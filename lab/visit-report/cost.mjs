// The send's own work, the report built and serialized, timed in node (not the page): lab/visit-report/check.mjs times nothing.
//   node lab/visit-report/cost.mjs     docs/adr/telemetry-in-production.md §8
import { deviceOf, reportOf } from "../../client/viewer/telemetry.js";

const page = { frames: 515, codec: "av1", delivery: "view", client: "ts", fill: true, window: "release", fillFrames: 515, by: "user", firstPictureMs: 812.6, firstExactMs: 8040.2, losslessPresses: 2,
  progress: { have: 515, total: 515, fillMs: 4100, seen: { exact: 500, inexact: 0, unchecked: 15, routes: { "av1-webcodecs": 500, "av1-dav1d": 15 } } },
  errors: Array.from({ length: 50 }, (_, i) => `frame ${i}: lossless: refused`) };
const telemetry = { at: 1500, have: 515, total: 515, decodedAhead: 12, cached: { ahead: 40, decoded: 475 }, fromCache: 0, wireMs: 21.5, decodeMs: { view: 3.2, level: null, exact: 41.7 }, allViewableMs: 2900, allExactMs: null,
  paintMs: 1.1, arrivals: { bytes: 12_345_678 }, link: { rttMs: 31, packetsLost: 2, packetsSent: 9000 } };
const ua = { userAgent: "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36", hardwareConcurrency: 8 };
const once = () => JSON.stringify(reportOf({ visit: "v", openedAt: 0, at: 9000, sent: 1, page, telemetry,
  device: deviceOf(ua, { width: 412, height: 915, dpr: 2.6 }, "Adreno") }));
for (let i = 0; i < 2000; i++) once();
const runs = [];
for (let r = 0; r < 9; r++) {
  const t0 = performance.now();
  for (let i = 0; i < 1000; i++) once();
  runs.push(((performance.now() - t0) * 1000) / 1000);
}
runs.sort((a, b) => a - b);
console.log(`one report built and serialized: median ${runs[4].toFixed(1)} µs (9 runs of 1000), ${once().length} bytes, 50 errors and two routes`);
