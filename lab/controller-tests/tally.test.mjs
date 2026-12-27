import assert from "node:assert/strict";
import test from "node:test";
import { drainLines, readTally } from "./tally.mjs";

const exit = [
  "udp :5433 client->server sent 900 lost 0 overflowed 0 codel 0 | server->client sent 1000 lost 10 overflowed 90 codel 0 swallowed 0 promoted 0",
  "flow server udp 127.0.0.1:1 127.0.0.1:2 packets 900 bytes 90000 sojourn p50 1.00 p99 2.00 ms",
  "flow client udp 127.0.0.1:5 127.0.0.1:1 packets 3 bytes 300 sojourn p50 0.50 p99 0.70 ms",
  "flow client udp 127.0.0.1:2 127.0.0.1:1 packets 1000 bytes 1200000 sojourn p50 54.10 p99 1254.56 ms",
  "flow client tcp 127.0.0.1:3 127.0.0.1:4 packets 10 bytes 5000 sojourn p50 9.00 p99 9.00 ms",
].join("\n");

/** Bytes sent are the delivered bytes scaled by every packet offered, lost and overflowed ones included. */
test("sent bytes count the dropped packets at the delivered mean size", () => {
  assert.equal(readTally(exit).sentBytes, 1320000);
});

/** The queue read is the server-to-client UDP flow's, the largest one, not the reverse direction's nor the static host's. */
test("the queue is the server-to-client udp flow's", () => {
  const t = readTally(exit);
  assert.equal(t.queueP50Ms, 54.1);
  assert.equal(t.queueP99Ms, 1254.56);
  assert.equal(t.deliveredBytes, 1200000);
});

/** A tally without the udp plane's line yields nothing rather than a row of zeros. */
test("no tally, no fields", () => {
  assert.equal(readTally("READY"), null);
});

/** Packets CoDel dropped are sent bytes too. */
test("sent bytes count codel's drops", () => {
  assert.equal(readTally(exit.replace("overflowed 90 codel 0", "overflowed 90 codel 50")).sentBytes, 1380000);
});

/** A visit's drain round lines are the BDP cap's verdicts from the server log, colours stripped, nothing else kept. */
test("the drain lines are the drain rounds alone", () => {
  const log = "INFO transport=x\n\x1b[2mT\x1b[0m INFO drain round controller=0 \x1b[3mverdict\x1b[0m=\"hold\"\nINFO other\n";
  assert.deepEqual(drainLines(log), ['T INFO drain round controller=0 verdict="hold"']);
});
