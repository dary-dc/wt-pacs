// node client/viewer/one-port.test.mjs — UDP and TCP on one number, when the first number tried is taken in either.
import assert from "node:assert/strict";
import { createSocket } from "node:dgram";
import { createServer } from "node:net";
import { udpAndTcpOnOnePort } from "./one-port.mjs";

const close = (s) => new Promise((r) => s.close(r));

/** Returns a pair bound to one number that is not `taken`, and both answer on it. */
async function pairAvoids(taken) {
  const { udp, tcp } = await udpAndTcpOnOnePort(() => {}, { first: taken });
  assert.equal(udp.address().port, tcp.address().port);
  assert.notEqual(tcp.address().port, taken);
  await close(udp);
  await close(tcp);
}

/** The race CI hit: the number TCP is given is already held in UDP; the pair moves to another number. */
{
  const held = createSocket("udp4");
  await new Promise((r) => held.bind(0, "127.0.0.1", r));
  await pairAvoids(held.address().port);
  await close(held);
}

/** The reverse: the first number tried is held in TCP; the pair moves to another number. */
{
  const held = createServer();
  await new Promise((r) => held.listen(0, "127.0.0.1", r));
  await pairAvoids(held.address().port);
  await close(held);
}

/** With nothing held, the kernel's free number is used in both. */
{
  const { udp, tcp } = await udpAndTcpOnOnePort(() => {});
  assert.equal(udp.address().port, tcp.address().port);
  await close(udp);
  await close(tcp);
}

/** A number never free in UDP exhausts the tries and says so, rather than binding UDP and TCP apart. */
{
  const held = createSocket("udp4");
  await new Promise((r) => held.bind(0, "127.0.0.1", r));
  await assert.rejects(udpAndTcpOnOnePort(() => {}, { first: held.address().port, tries: 1 }), /after 1 tries/);
  await close(held);
}
console.log("one-port: ok");
