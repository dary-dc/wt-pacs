// The viewer's check against LAB_HOST_URL, once per arm a round, the arms in lab/order.mjs's order: docs/design/net-client-actions.md §4.
// Every line is the check's own, prefixed with its round and arm; the exit is non-zero when any check failed.
// `"check": "exact"` runs exact.mjs instead, the exact frame on request of a host deployed with its pair.
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { order } from "../order.mjs";

const ask = JSON.parse(readFileSync(new URL("ask.json", import.meta.url), "utf8"));
const check = new URL(ask.check === "exact" ? "exact.mjs" : "../../client/viewer/check.mjs", import.meta.url).pathname;
let failed = 0;
for (let round = 0; round < ask.rounds; round++) {
  for (const arm of order(ask.arms, round)) {
    const url = new URL(process.env.LAB_HOST_URL);
    if (ask.series) url.searchParams.set("series", ask.series);
    url.searchParams.set("client", arm);
    const r = spawnSync("node", [check, "--url", url.href, "--decoder", ask.decoder, "--client", arm], { encoding: "utf8", timeout: 600_000 });
    for (const line of `${r.stdout ?? ""}${r.stderr ?? ""}${r.error ? `${r.error.message}\n` : ""}`.split("\n").filter(Boolean)) {
      console.log(`round=${round} arm=${arm} ${line}`);
    }
    if (r.status !== 0) failed++;
  }
}
console.log(`net-check: ${failed} of ${ask.rounds * ask.arms.length} checks failed`);
process.exit(failed ? 1 : 0);
