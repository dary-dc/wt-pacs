import { test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { ARMS, ORDERS, nginxConf, placesOpen, saturation, sessionEnds, skmem } from "./readings.mjs";

/** TCP counts its receive, queued and reserved bytes (wmem_alloc is inside the queue); UDP its receive, in-flight and reserved. */
test("skmem sums the server's sockets by protocol", () => {
  const ss = [
    "tcp   ESTAB 0 0 10.77.0.2:4433 10.77.0.1:5000",
    "\t skmem:(r10,rb131072,t500,tb46080,f4000,w9000,o0,bl0,d0)",
    "udp   UNCONN 0 0 10.77.0.2:4433 0.0.0.0:*",
    "\t skmem:(r20,rb212992,t300,tb212992,f100,w0,o0,bl0,d0)",
  ].join("\n");
  assert.deepEqual(skmem(ss), { tcp: 10 + 4000 + 9000, udp: 20 + 300 + 100 });
});

/** A QUIC place returns at its `session path` line; a WebSocket's while its socket lives. */
test("places open by arm", () => {
  const log = "x INFO session path mtu=1\nx INFO session closed by peer err=closed\nx INFO session path mtu=2\n";
  assert.equal(placesOpen(ARMS.WT, 3, "", log), 1);
  assert.equal(placesOpen(ARMS.NQ, 2, "", log), 0);
  assert.equal(placesOpen(ARMS.WS, 3, "ESTAB a\nCLOSE-WAIT b\n", log), 2);
  assert.deepEqual(sessionEnds(log), { quic: 2, quic_by_peer: 1, quic_error: 0, ws_by_peer: 0, ws_error: 0 });
});

/** Cumulative /proc/stat rows from per-second [busy %, softirq %] a core. */
function run(seconds) {
  const sum = seconds[0].map(() => [0, 0, 0, 0, 0, 0, 0, 0]);
  return [{ t: 0, cores: sum.map((c) => [...c]) }, ...seconds.map((per, k) => {
    per.forEach(([busy, softirq], c) => {
      sum[c][0] += busy - softirq;
      sum[c][3] += 100 - busy;
      sum[c][6] += softirq;
    });
    return { t: (k + 1) * 1000, cores: sum.map((c) => [...c]) };
  })];
}

/** One second at 0.9 is not over 1 s; two running are, and the reading that reached it is named. */
test("saturation needs two bins running at 0.9", () => {
  const idle = [[10, 0], [10, 0], [10, 0], [10, 0]];
  const hot = [[95, 0], [10, 0], [10, 0], [10, 0]];
  assert.equal(saturation(run([idle, hot, idle, hot, idle])).saturated, false);
  const s = saturation(run([idle, hot, hot, idle]));
  assert.equal(s.saturated, true);
  assert.equal(s.by, "server");
  assert.equal(saturation(run([idle, [[10, 0], [95, 0], [95, 0], [95, 0]], [[10, 0], [95, 0], [95, 0], [95, 0]]])).by, "clients");
});

/** Every arm an order names exists, and the main order is §A1's six with the A/A copy of the baseline. */
test("the orders name only arms that exist", () => {
  for (const o of Object.values(ORDERS)) for (const a of o.arms) assert.ok(ARMS[a], a);
  assert.deepEqual(ORDERS.main.arms, ["WS", "WS'", "WS-lowat", "WT", "WT-bound", "NQ", "NQ-bound"]);
});

/** The tunnel's forms differ by the deploy files' two levers alone: `before` has neither, `keepalive` one, `fix` both. */
test("nginx's forms: before drops so_keepalive and send_timeout, keepalive drops send_timeout, fix keeps both", () => {
  const root = new URL("../../deploy/nginx/", import.meta.url);
  const [entrypoint, websocket] = ["entrypoint.sh", "websocket.conf"].map((f) => fs.readFileSync(new URL(f, root), "utf8"));
  const at = { listen: "10.77.0.2:443", upstream: "10.77.0.2:4433", dir: "/t" };
  const fix = nginxConf("fix", entrypoint, websocket, at);
  const before = nginxConf("before", entrypoint, websocket, at);
  assert.match(fix.text, /listen 10\.77\.0\.2:443 ssl so_keepalive=20s:5s:2;/);
  assert.match(fix.text, /send_timeout\s+30s;/);
  assert.match(before.text, /listen 10\.77\.0\.2:443 ssl;/);
  assert.doesNotMatch(before.text.replace(/#.*$/gm, ""), /so_keepalive|send_timeout/);
  assert.equal(before.send_timeout, "60s (default)");
  const keepalive = nginxConf("keepalive", entrypoint, websocket, at);
  assert.equal(fix.text.replace(/^\s*send_timeout\s+30s;\n/m, ""), keepalive.text);
  assert.equal(keepalive.text.replace(" so_keepalive=20s:5s:2", ""), before.text);
  assert.throws(() => nginxConf("other", entrypoint, websocket, at), /STOP/);
  for (const t of [fix.text, before.text]) assert.match(t, /proxy_pass\s+https:\/\/\$websocket;[\s\S]*set\s+\$websocket 10\.77\.0\.2:4433;|set\s+\$websocket 10\.77\.0\.2:4433;[\s\S]*proxy_pass/);
});
