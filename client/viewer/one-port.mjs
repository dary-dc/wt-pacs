import { createSocket } from "node:dgram";
import { createServer } from "node:net";

const bound = (s, listen) =>
  new Promise((ok, fail) => {
    s.once("error", fail);
    listen(() => (s.off("error", fail), ok()));
  });

/**
 * A UDP socket and a TCP server on one port number of 127.0.0.1. UDP and TCP keep separate port spaces, so the
 * number TCP is given may be taken in UDP: then both are given up and another number tried, `tries` times.
 */
export async function udpAndTcpOnOnePort(onConnection, { first = 0, tries = 8 } = {}) {
  for (let i = 0, port = first; i < tries; i++, port = 0) {
    const tcp = createServer(onConnection);
    try {
      await bound(tcp, (r) => tcp.listen(port, "127.0.0.1", r));
    } catch (e) {
      if (e.code !== "EADDRINUSE") throw e;
      continue;
    }
    const udp = createSocket("udp4");
    try {
      await bound(udp, (r) => udp.bind(tcp.address().port, "127.0.0.1", r));
      return { udp, tcp };
    } catch (e) {
      await new Promise((r) => tcp.close(r));
      if (e.code !== "EADDRINUSE") throw e;
    }
  }
  throw new Error(`no port number free in both UDP and TCP after ${tries} tries`);
}
