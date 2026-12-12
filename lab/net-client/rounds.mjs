// The viewer's check against LAB_HOST_URL, once per arm a round, the arms in lab/order.mjs's order: docs/design/net-client-actions.md §4.
// With `cell` (one, or a list taken in turn) the check is jump.mjs's timing; with `minutes`, rounds until that time is up, while lab/host/arms.sh
// switches server arms. Each check's `stamp` line: its UTC ms and the runner's UDP receive-buffer drops, for arms.py.
// Every line is the check's own, prefixed with its round and arm; the exit is non-zero when any check failed.
// `"check": "exact"` runs exact.mjs instead, the exact frame on request of a host deployed with its pair.
import { spawn, spawnSync } from "node:child_process";
import { existsSync, openSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { order } from "../order.mjs";
import { goodput } from "./tcp-flow.mjs";

const ask = JSON.parse(readFileSync(new URL("ask.json", import.meta.url), "utf8"));
const cells = [].concat(ask.cell ?? []);
const script = cells.length ? "jump.mjs" : ask.check === "exact" ? "exact.mjs" : "../../client/viewer/check.mjs";
const check = new URL(script, import.meta.url).pathname;
const until = ask.minutes ? Date.now() + ask.minutes * 60_000 : Infinity;
// FT is F with tcp-flow.mjs started LEAD_MS before the visit; T is the flow alone for ALONE_MS. Goodput is read after the lead.
const LEAD_MS = 5_000;
const ALONE_MS = 20_000;
const pause = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);

function flowOn(url) {
  const out = join(tmpdir(), `tcp-flow-${process.pid}-${Date.now()}`);
  const log = openSync(`${out}.log`, "w");
  const child = spawn("node", [new URL("tcp-flow.mjs", import.meta.url).pathname, "--url", url.origin + "/", "--out", out], { stdio: ["ignore", log, log] });
  return { child, out };
}

/** The flow stopped, its goodput after the lead to `to`, and whatever it printed. */
function flowOff({ child, out }, cell, from, to) {
  child.kill();
  const read = (f) => (existsSync(f) ? readFileSync(f, "utf8") : "");
  const mbps = goodput(read(out), from, to);
  const said = read(`${out}.log`).split("\n").filter(Boolean);
  return { ok: mbps !== null, lines: [`tcp cell=${cell} goodput_mbps=${mbps === null ? "none" : mbps.toFixed(2)} from=${from} to=${to}`, ...said] };
}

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
    const name = cells.length ? cells[checks % cells.length] : null;
    const args = name ? ["--url", url.href, "--cell", name === "FT" ? "F" : name] : ["--url", url.href, "--decoder", ask.decoder, "--client", arm];
    const [t0, drops0] = [Date.now(), rcvbufErrors()];
    const flowing = name === "FT" || name === "T" ? flowOn(url) : null;
    if (flowing) pause(name === "T" ? ALONE_MS : LEAD_MS);
    let r = name === "T" ? { status: 0 } : spawnSync("node", [check, ...args], { encoding: "utf8", timeout: 600_000 });
    const flowed = flowing && flowOff(flowing, name, t0 + LEAD_MS, Date.now());
    if (flowed && !flowed.ok) r = { ...r, status: r.status || 1 };
    const [t1, drops1] = [Date.now(), rcvbufErrors()];
    console.log(`round=${round} arm=${arm} stamp t0=${t0} t1=${t1} rcvbuf_errors=${drops0} ${drops1} exit=${r.status}`);
    for (const line of `${r.stdout ?? ""}${r.stderr ?? ""}${r.error ? `${r.error.message}\n` : ""}${flowed ? flowed.lines.join("\n") : ""}`.split("\n").filter(Boolean)) {
      console.log(`round=${round} arm=${arm} ${line}`);
    }
    checks++;
    if (r.status !== 0) failed++;
  }
}
console.log(`net-check: ${failed} of ${checks} checks failed`);
process.exit(failed ? 1 : 0);
