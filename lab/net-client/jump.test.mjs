// jump.mjs against a local page.
//   NODE_PATH=$(npm root -g) node lab/net-client/jump.test.mjs
import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import http from "node:http";
import { fileURLToPath } from "node:url";

const page = `<!doctype html><script>setTimeout(() => { throw new Error("Opening handshake failed"); }, 50);</script>`;
const server = http.createServer((_, res) => res.end(page));
await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
const url = `http://127.0.0.1:${server.address().port}/`;

/** A page error ends the visit at once, as a failed check naming the error, not after the 180 s wait for a frame. */
{
  const t0 = Date.now();
  const jump = fileURLToPath(new URL("./jump.mjs", import.meta.url));
  const run = await new Promise((ok) => execFile(process.execPath, [jump, "--url", url, "--cell", "F"], { timeout: 30_000 },
    (err, stdout) => ok({ status: err?.code ?? 0, signal: err?.signal, stdout })));
  const line = run.stdout.split("\n").find((l) => l.startsWith("jump "));
  assert.ok(line, `no jump line within 30 s (status ${run.status}, signal ${run.signal})`);
  const row = JSON.parse(line.slice(5));
  assert.equal(run.status, 1);
  assert.equal(row.error, "page error: Opening handshake failed");
  assert.equal(row.pageError, "Opening handshake failed");
  assert.ok(Date.now() - t0 < 30_000);
}
server.close();
console.log("jump: a page error ends the visit: ok");
