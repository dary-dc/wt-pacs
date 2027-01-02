import { LINKS, SPEC, visit } from "./model.mjs";
const path = [599, ...Array.from({ length: 15 }, (_, k) => 598 - k)];
for (const [name, base] of [["r150", { ...LINKS.r150, queue: 170 * 1452 }], ["r40", { ...LINKS.r40, queue: 170 * 1452 }]])
  for (const cwnd of [400_000, 500_000, 600_000, 650_000, 700_000, 800_000, 1_000_000]) {
    const link = { ...base, cwnd, window: 6 << 20, count: "segments", piece: 65536 };
    const r = visit({ link, rules: SPEC, list: true, path, frames: 600, frameBytes: () => 50_000, budget: 819, fromDial: true, afterMs: Math.round(1050 + 2 * link.oneWay + 20) });
    const at = r.waits[0].at, got = r.landed.find((f) => f.i === 599 && f.t >= at).t;
    console.log(name, "cwnd", cwnd, "jump", r.waits[0].wait, "ahead", r.landed.filter((f) => f.t >= at && f.t < got).length, "drops", r.dropped, "all", r.landed.at(-1).t - r.landed[0].t);
  }
