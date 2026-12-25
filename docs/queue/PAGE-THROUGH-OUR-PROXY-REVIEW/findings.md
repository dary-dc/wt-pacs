# PAGE-THROUGH-OUR-PROXY-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/page-through-our-proxy` at `73e4a6300`, draft PR 909 into
`claude/app-docs-gather`, against its brief and §Reviews of `docs/queue-measure-2026-12-22.md`. 2026-12-25.

## What was checked, and held

* **Protocol before the runs** (read from git and the Actions API): `950087f4f` pushed 16:52:21 UTC; the first run
  (51817904740) was created 16:55:27; §§1–4 are unchanged from `950087f4f` to `73e4a6300` (the diff removes only
  "*Not yet run.*"). The iOS amendment's commit `1b33a95d0` (18:04:09) came before its counted run 51828565565 (18:22:39).
* **Rows are what the page says**: both tables and every count in the Android and iOS bullets were recomputed from
  `rows/*/rows.jsonl` and match (Android 160/160 exact in all 12 counted visits; proxied: 1 WebSocket, 0 WebTransport,
  2 tunnels, moves 0 or 4; iOS: 71 page tunnels, socket tunnels 0 or 1, WebTransport 1 or 0). Order is seeded and
  interleaved (`plan.jsonl`).
* **Sources, verbatim at the tags named** (fetched here): Chromium `162.0.8239.1`
  `dedicated_web_transport_http3_client.cc:772` "`// If a proxy is configured, we fail the connection.`"; WebKit
  `d8e21fca` `NetworkTransportSessionCocoa.mm:283` `proxyConfigurationRequiresTCPProtocols()`.
* **Mutants redone**: `--alter-byte 2` through a local relay turned the target's "I am" into "I `m" (one byte flipped,
  logged); the unused check is `visit.py:107-108` (tunnels > 0 and no WebTransport), read.
* **Rules**: the workflow is new, on the row's branch only, `contents: read`, no secret, actions pinned by commit;
  nothing outside `lab/`, the workflow, the evidence page, `docs/app/README.md` and the line doc changed.

## The server's side: which address the frames came from (the brief's first addition)

*Measured, from the committed logs.* **By address, the fixture cannot tell.** On Android every page request in nginx's log
(`compose.log`, 495 lines) comes from `172.18.0.1`, the compose bridge's gateway, whether the page dialled direct or through
the relay (the 350 `127.0.0.1` lines are the health check's `Wget`); series-server logs no peer address for a WebTransport
session or a WebSocket. **By time and bytes, it can**: each of nginx's six `101` lines (102 485 817–821 B sent) closes in the
same second as a relay server-end stream of 103 038 580–624 B down (17:25:45, 17:26:56, 17:28:53, 17:31:37, 17:34:22,
17:34:45), six of six, and the relay carried no stream in the direct visits. On iOS, the three `proxied-ws` WebSockets are
the relay's three 3 074 456–457 B streams to `127.0.0.1:4433`, and the alter mutant's four WebSocket tunnels (18:34:20–21)
are series-server's four `BadRecordMac` WebSocket ends at 18:34:21: the server saw the altered bytes arrive through the relay
and refused them.

## Reaching another host through the relay's server end (the brief's second addition)

*Measured here*, `page-relay` built from `73e4a6300`, both ends on loopback, a target that names itself and a second listener
that is not a target:

| tried | answer |
| --- | --- |
| `CONNECT` the served origin | 200, the target |
| `CONNECT` the other listener's `host:port`; the target's own raw `host:port`; the origin in capitals | 403 at the phone end |
| `GET http://other/` (absolute form) | 405 at the phone end |
| a phone end of our own build listing three origins, so its streams send index 0, 1, 2 | index 0 reaches the target; 1 and 2: "no such target", nothing opened |

So no other host was reached: the server end opens only a target it was started with. **But it authenticates no client**:
the pin protects the phone from a false server, not the server from a stranger, and the phone end listing its own origins
reached the target as freely as the real one. Every target is open to anyone who can reach the end's UDP port.

## Blocker

**B1. The server end's address and safety claims, as written, are not what the rows and the code show.**
* §4 as measured: "The server's end saw every reader at its own address (127.0.0.1); admission by address would count
  the relay." The relay's end saw the emulator at `127.0.0.1` (the emulator's NAT); the server (nginx) saw `172.18.0.1` for
  the relay *and* for the direct page, so this fixture does not show that admission would count the relay. That stays
  *theory* (it holds in this review's probe: the target sees the relay end's address), and the server-side proof is the
  time-and-bytes match above.
* §2: "opens, for each stream, a TCP connection to the one address it was started with: no address crosses the wire, so
  it cannot be asked for another host." Since `40331ea8b` the stream's first byte picks one of several targets; it still
  cannot name a host, but one byte does cross the wire.
* §4: "its exposure is the port's own". It is not when a target is reachable only on loopback, as the iOS run's
  `127.0.0.1:4433` was behind `0.0.0.0:4434`; and no client is authenticated (above). The brief asked for this price
  "honestly": it is the one line of the price about safety.

## Minors (no fix row of their own; gathered with B1's fix)

* m1. The amendment's heading says 18:40; its commit is 18:04:09.
* m2. On Android the alter mutant broke the page's loads before its WebSocket opened (nginx saw 0 upgrades; the tunnels
  carried 192 kB, 108 kB and 6 kB down), so it did not exercise the frames' path there; on iOS it did (above). Say so.
* m3. Run 51818354763 (iOS at `40331ea8b`, the page server not up, no counted rows) is not among the reported misses;
  51826314250 is.
* m4. A price line *theory*: on Android the phone end's loopback port can be dialled by any app on the device.
