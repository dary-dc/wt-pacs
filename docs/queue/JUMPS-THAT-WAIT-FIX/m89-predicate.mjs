import { stepsOf } from "/home/user/wt-pacs/client/viewer/telemetry.js";
const check = (steps) => steps.every(([, , , where]) => [0, 1, 2].includes(where));
const frames = [1, 2, 3, 2, 1, 2];
for (const wired of [true, false]) {
  const s = stepsOf(0);
  frames.forEach((f, k) => { s.step(k * 300, f); if (wired) s.told({ i: f, held: true, filling: false }); });
  console.log(wired ? "wired" : "M8/M9 (no tell reaches the page)", check(s.list) ? "green" : "red");
}
