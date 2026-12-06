# How many sessions a server admits, and what one past the bound costs

The question: the accept loop spawned a task for every connection with no bound
([`../transport-conclusions.md`](../transport-conclusions.md) §9 item 9), so one client could exhaust a host. What is
the smallest bound that keeps a host up, what does a refused page see, and what does the bound cost an admitted
session? Built and measured 2026-12-06 by queue row ENDPOINT-ADMISSION, from `claude/release-2026-12-07` at
`972b5fe3b`. The design is [`../../WIRE.md`](../../WIRE.md) §How many sessions a server admits.

## Sources (read 2026-12-06, quoted verbatim)

quinn 0.11.11 `src/incoming.rs`, the version the lock file holds:

* `Incoming::refuse`: "Reject this incoming connection attempt"
* `Incoming::ignore`: "Ignore this incoming connection attempt, not sending any packet in response"
* `Incoming::remote_address`: "The peer's UDP address"

quinn-proto 0.11.18 `src/endpoint.rs`: `refuse` returns `self.initial_close(…, TransportError::CONNECTION_REFUSED(""))`,
a packet built from the Initial keys the `Incoming` already holds, so no TLS work is spent on a refused dial.
`src/config/mod.rs`, `ServerConfig::max_incoming`: "While this limit is reached, new incoming connection attempts are
immediately refused." (default 65 536; it bounds dials not yet accepted, not sessions open, so it is no session bound.)

RFC 4291 §2.5.4 (fetched 2026-12-06): "All Global Unicast addresses other than those that start with binary 000 have
a 64-bit interface ID field (i.e., n + m = 64)", so one link, and in practice one subscriber, holds a whole /64: the bound counts an IPv6 client by its /64.

## What was built

`server/src/transport/admission.rs`: a count in all and a count per client key under one lock; a place is taken in
the accept loop before `Incoming::accept` and before a WebSocket's TLS, and given back when the session's task ends.
Defaults 1024 and 64, flags `--max-sessions` and `--max-sessions-per-address` ([`../../defaults.md`](../../defaults.md)).
Both numbers are **guesses**: nothing here measured where a host runs out.

## Results

**Tests and mutants.** Three unit tests (`admission.rs`) and one end-to-end test on both carriers
(`server.rs`, `one_session_past_the_bound_is_refused_on_either_carrier`). Ten mutants, each killed by at least one:
the QUIC dial not checked; the WebSocket not checked; `refuse` replaced by `ignore` (the client waits out its
five-second test bound); no bound at all; no bound in all; no bound per address; a place never given back; a
client's count never given back; IPv6 counted by address, not /64; a mapped IPv4 address not made canonical.
The server suite: 157 + 7 + 1 passed.

**What a refused page sees** (*measured*, headless Chromium 158, loopback, `--max-sessions-per-address 1`;
[`lab/admission/probe.cjs`](../../../lab/admission/probe.cjs), rows in
[`lab/admission/results-2026-12-06/probe.txt`](../../../lab/admission/results-2026-12-06/probe.txt)):

| dial | result | ms |
| --- | --- | ---: |
| first WebTransport | open | 15 |
| second WebTransport | `WebTransportError` source `session`, "Opening handshake failed." | 10 |
| WebSocket | close 1006, no reason (the server logged two refusals: the browser dialled twice) | 16 |
| third WebTransport, after the first closed | open | 19 |

A page cannot tell a refusal from a server that is down. The downloader's first dial fails at once with that error;
a re-dial after a lost session tries five times a second apart (`client/transport/downloader.js`, `deadlines`;
*read*, not run against a bound).

**The bound's cost on an admitted session** (*measured*; [`lab/admission/cell.sh`](../../../lab/admission/cell.sh),
rows in [`lab/admission/results-2026-12-06/cell.tsv`](../../../lab/admission/results-2026-12-06/cell.tsv)): release
builds of the parent `972b5fe3b` and the tip, `cold_open` on loopback, 20 triples parent / tip / parent again,
the order reversed every other triple, 40 cold opens a run, one session open at a time; fixture
`us_cine_smoke` frame 0 (19 bytes), so the cell times the open, not a transfer.

| variant | session open, median of 20 run medians | first byte, the same |
| --- | ---: | ---: |
| parent | 1.9 ms | 2.2 ms |
| tip | 1.9 ms | 2.2 ms |
| parent again (A/A) | 1.85 ms | 2.2 ms |

Tip minus parent, median of the 20 paired differences: 0.0 ms on both; the tip slower in 8 of 20 pairs on the open
and 7 of 20 on the first byte, the A/A pair in 6 and 7. **A tie**, at the harness's 0.1 ms print resolution.
*Theory*: one uncontended lock and one hash-map insert per accept, well under a microsecond, against a 2 ms
handshake.

**Where this host saturates**: it was not reached. One session at a time on a 4-vCPU container, loopback, load
under 1. Nothing is claimed about the lock under a flood of dials, about a real link, or about where a host runs out
of memory or descriptors; the thousand-stalled-sessions run of §9 item 9 would size the in-all number.

## Verdict, with its scope

A dial past the bound is refused before any TLS work, on both carriers, and costs an admitted session nothing this
cell can see (loopback, one session at a time, one fixture). The numbers 1024 and 64 stay guesses until the stall run
sizes them. Not merged: for the owner's release.
