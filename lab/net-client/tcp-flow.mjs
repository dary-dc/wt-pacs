// The fairness flow beside a visit: one TCP connection to the host's nginx (HTTP/2), its largest web file fetched again and
// again with eight requests in flight, the bytes received appended to --out as `<utc ms> <bytes>` every 250 ms until killed.
// docs/transport/bbr-cost.md §BBR-HOST-THREE (on claude/bbr-host-three).
//   node lab/net-client/tcp-flow.mjs --url https://host/ --out FILE
import http2 from "node:http2";
import { appendFileSync } from "node:fs";

const FILE = "/client/decode/wasm/built/dav1d/dav1d.wasm";
const IN_FLIGHT = 8;
const WINDOW = 16 * 1024 * 1024;

/** Mbit/s received between `from` and `to` (UTC ms) from `<utc ms> <bytes>` lines, read at the stamps nearest inside. */
export function goodput(text, from, to) {
  const stamps = text.split("\n").filter(Boolean).map((l) => l.split(" ").map(Number)).filter(([t]) => t >= from && t <= to);
  if (stamps.length < 2) return null;
  const [[t0, b0], [t1, b1]] = [stamps[0], stamps.at(-1)];
  return t1 > t0 ? ((b1 - b0) * 8) / ((t1 - t0) * 1000) : null;
}

function flow(url, out) {
  const session = http2.connect(url, { settings: { initialWindowSize: WINDOW } });
  let bytes = 0;
  session.on("error", (e) => {
    console.log(`tcp error=${e.code ?? e.message}`);
    process.exit(1);
  });
  session.on("connect", () => session.setLocalWindowSize(4 * WINDOW));
  const get = () => {
    const req = session.request({ ":path": FILE });
    req.on("data", (chunk) => (bytes += chunk.length));
    req.on("end", get);
    req.on("error", () => {});
    req.end();
  };
  for (let i = 0; i < IN_FLIGHT; i++) get();
  setInterval(() => appendFileSync(out, `${Date.now()} ${bytes}\n`), 250);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const arg = (name) => process.argv[process.argv.indexOf(name) + 1];
  flow(arg("--url"), arg("--out"));
}
