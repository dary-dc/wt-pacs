// The viewer's check against LAB_HOST_URL, once per arm a round, the arms in lab/order.mjs's order: docs/design/net-client-actions.md §4.
// With `cell` (one, or a list taken in turn) the check is jump.mjs's timing; with `minutes`, rounds until that time is up, while lab/host/arms.sh
// switches server arms. Each check's `stamp` line: its UTC ms and the runner's UDP receive-buffer drops, for arms.py.
// Every line is the check's own, prefixed with its round and arm; the exit is non-zero when any check failed.
// `"check": "exact"` runs exact.mjs instead, the exact frame on request of a host deployed with its pair.
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { order } from "../order.mjs";

const ask = JSON.parse(readFileSync(new URL("ask.json", import.meta.url), "utf8"));
const cells = [].concat(ask.cell ?? []);
const script = cells.length ? "jump.mjs" : ask.check === "exact" ? "exact.mjs" : "../../client/viewer/check.mjs";
const check = new URL(script, import.meta.url).pathname;
const until = ask.minutes ? Date.now() + ask.minutes * 60_000 : Infinity;

/** UDP datagrams the kernel dropped for a full receive buffer, IPv4 and IPv6 together. */
function rcvbufErrors() {
  const [names, values] = readFileSync("/proc/net/snmp", "utf8").split("\n").filter((l) => l.startsWith("Udp:")).map((l) => l.split(/\s+/));
  const v6 = existsSync("/proc/net/snmp6") ? readFileSync("/proc/net/snmp6", "utf8").match(/^Udp6RcvbufErrors\s+(\d+)/m) : null;
  return Number(values[names.indexOf("RcvbufErrors")]) + Number(v6?.[1] ?? 0);
}

let failed = 0;
let checks = 0;
for (let round = 0; ask.minutes ? Date.now() < until : round < ask.rounds; round++) {
  for (const arm of order(ask.arms, round)) {
    const url = new URL(process.env.LAB_HOST_URL);
    if (ask.series) url.searchParams.set("series", ask.series);
    url.searchParams.set("client", arm);
    const args = cells.length ? ["--url", url.href, "--cell", cells[checks % cells.length]] : ["--url", url.href, "--decoder", ask.decoder, "--client", arm];
    const [t0, drops0] = [Date.now(), rcvbufErrors()];
    const r = spawnSync("node", [check, ...args], { encoding: "utf8", timeout: 600_000 });
    const [t1, drops1] = [Date.now(), rcvbufErrors()];
    console.log(`round=${round} arm=${arm} stamp t0=${t0} t1=${t1} rcvbuf_errors=${drops0} ${drops1} exit=${r.status}`);
    for (const line of `${r.stdout ?? ""}${r.stderr ?? ""}${r.error ? `${r.error.message}\n` : ""}`.split("\n").filter(Boolean)) {
      console.log(`round=${round} arm=${arm} ${line}`);
    }
    checks++;
    if (r.status !== 0) failed++;
  }
}
console.log(`net-check: ${failed} of ${checks} checks failed`);
process.exit(failed ? 1 : 0);
