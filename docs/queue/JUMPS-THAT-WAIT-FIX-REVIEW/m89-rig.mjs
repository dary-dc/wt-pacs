// Review rig: telemetry-check.mjs's new predicate over a report built by the page's own stepsOf/reportOf.
import { stepsOf, reportOf } from "../../../client/viewer/telemetry.js";
const pred = (steps) => steps.every(([, , , where]) => [0, 1, 2].includes(where));
for (const tells of [true, false]) {
  const s = stepsOf(0);
  [3, 4, 5, 6].forEach((f, k) => { s.step(250 * (k + 1), f); if (tells) s.told({ i: f, held: k % 2 === 0, filling: k === 1 }); });
  const r = JSON.parse(JSON.stringify(reportOf({ visit: "v", openedAt: 0, at: 2000, sent: 0, page: { errors: [], progress: { seen: { routes: {} } } }, telemetry: null, device: {}, steps: s })));
  console.log(tells ? "tells (tip):" : "no tells (M8/M9):", pred(r.steps) ? "green" : "RED", JSON.stringify(r.steps));
}
