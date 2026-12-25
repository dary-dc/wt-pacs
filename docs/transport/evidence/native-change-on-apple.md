# Which way does our own QUIC client take a network change on Apple's system?

*Pre-registered 2026-12-25, before the first counted run, by the session that runs it (the measure queue of
2026-12-22: the page pushed first, its commit cited in the result). Labels: **source** (a vendor document, a header or
pinned code, quoted verbatim, read 2026-12-25), **measured** (a row saw it, the rows named), **derived**, **theory**
(follows from sources, not checked). It builds on [`apple-network-change.md`](apple-network-change.md) §2 (the runner,
what one host can build, Safari across a removed address) and repeats none of it.*

## The decision

Which of three ways our own transport takes a network change on an iPhone: (1) **reconnect** — quinn dials a new
connection from the new address on the path monitor's word; (2) **migrate** — quinn moves the same connection to a
socket on the new address (`Endpoint::rebind_abstract`) on that word; (3) **handover** — Apple's Network.framework QUIC
with `multipathServiceType = .handover`, the framework moving by itself. No client of ours has crossed a network change
on Apple's system before this page.

| outcome | leads to |
| --- | --- |
| the monitor speaks after the loss; migrate keeps its one connection and every frame; reconnect does too on a second | migrate on the monitor's word is the iPhone's way, reconnect its fallback; handover stays unshown (§1) |
| the monitor speaks; migrate fails (refused, closed, a frame lost) where reconnect does not | reconnect is the way on Apple's system; why migrate failed is the next row |
| the monitor stays silent for this loss | neither arm can act on its word here; the trigger on Apple's system falls back to a failed send or silence (the switch client's `stall`), measured by a follow-up row; nothing is decided between (1) and (2) |
| the check acts without the monitor's word | the run cannot tie an arm's act to the monitor: void |

## 1. What `.handover` needs, and whether a runner can show it (sources)

Apple, *NWParameters.MultipathServiceType.handover* (*source*): "Enable multipath, but only use other interfaces when
the primary interface is lost." The property `NWParameters.multipathServiceType`: "An option to allow connections to use
multipath protocols."; its availability "iOS: 12.0.0 -", "macOS: 10.14.0 -" among others. WWDC22 session 10078, *Reduce
networking delays for a more responsive app* (*source*): "When a device moves from Wi-Fi to cellular, it takes time to
reestablish new connections and that can make your application stall. Using connection migration eliminates those
stalls. To opt in, set the multipathServiceType property to .handover on your URLSession configuration, or on your
NWParameters.", with the sample `let parameters = NWParameters .quic(alpn: [ "myproto" ]) parameters.multipathServiceType = .handover`.

* **An entitlement.** Apple, *Multipath Entitlement* (*source*): "A Boolean value indicating whether your app may use
  Multipath protocols to seamlessly transition between Wi-Fi and cellular networks.", availability "iOS: 3.0.0 -",
  "iPadOS: 3.0.0 -", "visionOS: 1.0.0 -": **no macOS**. Apple, *Improving network reliability using Multipath TCP*
  (*source*) lists as required "Enable the … com.apple.developer.networking.multipath in the Xcode Capabilities pane";
  that page is about Multipath TCP. Whether QUIC's `.handover` on `NWParameters` needs it on iOS no Apple page found
  says (*not known*); the MPTCP project's macOS page (mptcp.dev, *source*, not Apple's) says only Aggregate needs it:
  "To be able to enable the Aggregate service type, it is required to add the MPTCP entitlement to the app not to have
  an error when picking it. For the other modes, no additional steps are required."
* **The server's support.** For QUIC the move is connection migration (RFC 9000 §9): the server must not send
  `disable_active_migration`. Ours allows it: `server/src/transport/server.rs` sets `quic.migration(true)` (quinn-proto
  0.11.19: "Whether to allow clients to migrate to new addresses … Enabled by default.") (*source*).
* **The kind of interface.** Apple names only Wi-Fi and cellular (above). Which interfaces count as "other interfaces"
  for Network.framework is closed source (*not readable*).

**The SDK's headers** (*source*, `headers.txt` of the first run, macOS SDK 26.5 and iOS SDK 26.5 alike, read
2026-12-25): `Network.framework/Headers/parameters.h`: "`nw_multipath_service_handover` Only use the expensive
interface when the when the primary one is not available", `nw_parameters_set_multipath_service` `API_AVAILABLE(macos(10.14),
ios(12.0), watchos(5.0), tvos(12.0))`; `Foundation.framework/Headers/NSURLSession.h`: `@property
NSURLSessionMultipathServiceType multipathServiceType API_AVAILABLE(ios(11.0)) API_UNAVAILABLE(macos, watchos, tvos);`.
So Network.framework takes `.handover` on macOS, URLSession does not, and "the expensive interface" is the one it
moves to (*derived*: cellular, which Apple marks expensive; a runner has none).

**So the runner cannot show it** (*derived*). On one host every route to the server is `lo0` (apple-network-change.md
§2: the session's address and `en0`'s own both route through `lo0`, *measured* 2026-12-22), so there is no "other
interface" that reaches the server, and `lo0` is never the interface lost; a runner has no cellular. A handover arm
here would only show a connection that does not move. **The arm is not run.** The run also prints the SDK's own
headers (`headers.txt`: `Network.framework/Headers/parameters.h` and `NSURLSession.h`, macOS and iOS SDKs) so the
availability above is read from the build's own files too.

## 2. The fixture, and what it lacks

On the runner of apple-network-change.md §2. The server (`series-server --raw-quic`, its native ALPN beside
WebTransport's) on `10.77.0.1`, a `lo0` alias that stays. The client, `lab/switch-client/`, binds its socket to a
**source address on a fake-Ethernet interface**: `10.78.0.2` on `feth0` (the "Wi-Fi") and `10.78.1.2` on `feth1` (the
"mobile", up throughout, as a phone's cellular is). The cut: `ifconfig feth0 inet 10.78.0.2 delete`, then `ifconfig
feth0 down`, at frame 16's first byte; the server's address stays, so only the client's side moves — the thing a
phone's switch does and Safari's fixture could not (there both ends lost the one address).

* **The OS's word** is Apple's path monitor: `lab/native-change-on-apple/monitor.swift`, an `NWPathMonitor` that writes
  one line per update (its status and each usable interface as `name:type`); each line reaches the client as the OS's
  word (`--monitor`), as an rtnetlink message does on Linux. The client acts on a word only when its chosen source
  changed.
* **The route lookup's stand-in.** One host routes a local destination over `lo0` whatever the source, so the source is
  not the route's: the client takes the first of `--sources 10.78.0.2,10.78.1.2` the host still holds. A phone would
  ask the route (the switch client's default). Named as a stand-in; it decides only *which* address, not *when*.
* **What it lacks.** No radio, no real link loss, no round trip (loopback), no NAT, no cellular; macOS, not iOS. So
  **no time here is a phone's**; times are read only between arms interleaved on the same runner.

**What carries to an iPhone** (*theory*): `NWPathMonitor` and `Network.framework` are the same API on iOS (the
availability lists above); the client's sockets are XNU's BSD sockets on both; quinn's migration is the same code.
What does not: whether and when the monitor speaks for a real Wi-Fi loss (the radio and `configd`), the entitlement
question of §1, the interface kinds, cellular's path, and iOS suspending a backgrounded app.

## Protocol

**Arms.** `reconnect` and `migrate` (switch-client `--trigger os --ask pace --pace-ms 100 --frames 0-63`, 64 frames of
128 KiB random bytes, a fresh client each round). **Cells.** `cut`: `none` (the control) and `loss` (the cut above).
**Check** (the brief's: the monitor's word dropped on purpose): each arm under `loss` run without `--monitor`.
**Order.** 6 rounds a cell an arm and 2 checks an arm, 28 a runner, in one order shuffled with seed 1225
(`drive.py`), on `macos-15` and `macos-26`. Before each round `feth0` is brought back up with its address, then 2 s.
Safari's page is not run: its driver orders its own rounds against its own server, so it cannot interleave unchanged;
its rows of 2026-12-22 (apple-network-change.md §2) stand as the web route's reference, not as a control here.

**What is read** (`rounds.py`, one line a round): `monitor_ms` (the first monitor update after the cut began),
`change_ms`, `acted_ms` (the move or the new dial), `resume_ms` (the first frame whole after the cut), the end
(`done`, or the 40 s timeout), frames whole of 64, `sent_per_needed` (UDP bytes in over every connection, the client's
`udp_rx`, per byte of the 64 frames' envelopes), connections, the client's failed sends. "Exact" is each frame whole
at its envelope's length with none `broken`; its content is guarded by QUIC's AEAD, not hashed here (*theory*).

**Predictions** (*theory*).

* N1 (`none`, both arms): `done`, 64/64, one connection, no change row, `sent_per_needed` ≤ 1.035 (the emulated run's
  2.4% over, [`switch-client/README.md`](../../../lab/switch-client/README.md), with margin). A miss voids that runner's
  other cells.
* N2 (`loss`, both): the monitor writes an update within 1 s of the cut that no longer lists `feth0`. Refuted if none
  within 5 s in 2 or more of an arm's 6 rounds: the third outcome.
* N3 (`loss`, `migrate`): a change on the monitor's word, a `move`, one connection, `done` 64/64, `sent_per_needed`
  ≤ 1.035. Refuted if 2 or more of 6 end otherwise.
* N4 (`loss`, `reconnect`): a change, a dial on connection 1, `done` 64/64, two connections; `sent_per_needed` up to a
  frame's bytes over N3's (the frame in flight at the cut asked again, 1/64). Refuted as N3.
* N5 (`loss`, between arms, the runner's times only): `resume_ms` of `reconnect` above `migrate`'s by its handshake;
  on loopback a few ms at most, so no verdict hangs on it.
* N6 (the check): no change row, no move or dial, the client's failed sends logged, the run ends at its 40 s timeout
  short of 64. Any act without the monitor voids the run's tie of act to word.

**What voids a round.** The client not starting, or the server's log showing it restarted: listed, not counted.

## Amendment 2026-12-25, after a void run (before any counted round)

The first run (CI run 51821881757 at `17bedc80b`, rows in [`rows/void-2026-12-25/`](../../../lab/native-change-on-apple/rows/void-2026-12-25/))
voided by N1 on both runners: every round of 56 ended `handshake timed out`, `none` cells included, while the server
logged each session (*measured*). Two setup changes, no prediction changed: the server is bound to `10.77.0.1`, not
`0.0.0.0` (a wildcard socket answers a local destination from that destination's own address, so the client heard its
answers from `10.78.0.2`, not from the server: *theory*, apple-network-change.md §2's `lo0` rule), and the run checks
a datagram each way per source (`round_trip.py`), putting each source's host route on `lo0` only if it fails, both in
`where.txt`. Seen in that run too: **the default path monitor listed only `en0:wiredEthernet`**, not `feth0` or
`feth1` (`where.txt`, both runners). So `monitor.swift` now runs three monitors, the default one and one each
`requiredInterfaceType: .wiredEthernet` and `.other`, each line tagged; any line is the OS's word, and the rows say
which one spoke. If none lists a `feth` interface, N2 is refuted by construction and the page's third outcome holds.

## Results (CI run 51825213115 at `5896dd0f5`, 2026-12-25)

**Fixtures.** `macos-15` (15.8.3) and `macos-26` (26.7.3), GitHub's arm64 runners; release builds; 64 frames of
128 KiB random bytes; loopback, no shaping; 28 rounds a runner in seed 1225's order, none voided. Rows:
[`rows/macos-15/`](../../../lab/native-change-on-apple/rows/macos-15/), [`rows/macos-26/`](../../../lab/native-change-on-apple/rows/macos-26/)
(`rounds.tsv` one line a round, `<order>-<arm>-<cut>.tsv` the client's rows, `where.txt`, `headers.txt`, `server.log`).
The setup check passed on both: a datagram each way from each `feth` source, answered from `10.77.0.1`, no host route
needed (`where.txt`). Nothing here is a time a phone would show; the host is idle, nowhere near saturation (one client,
loopback).

| cell (each runner) | rounds | end | frames whole | `sent_per_needed` | conns | monitor update after the cut | change row |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `none`, both arms | 6 + 6 | `done` 12 of 12 | 64/64 | 1.024 | 1 | — | 0 |
| `loss`, `migrate` | 6 | `timeout` 6 of 6 | 17/64 | 1.026 | 1 | **0 of 6** | 0 |
| `loss`, `reconnect` | 6 | `timeout` 6 of 6 | 17/64 | 1.026 | 1 | **0 of 6** | 0 |
| check (monitor dropped), both | 2 + 2 | `timeout` 4 of 4 | 17/64 (one 18/64) | 1.026 | 1 | — | 0 |

The same on both runners, round for round (*measured*). In every `loss` round the cut ran (`switch_exit` 0, 41–182 ms
after it began), the client's next send failed 93–113 ms after the cut began, `Can't assign requested address (os
error 49)`, and every later one did too (61–92 a round), until quinn's idle timeout closed the connection at about 30 s
(`closed conn=0 timed out`) and the run ended at 40 s. The three monitors each wrote one update at the client's start,
every one listing only `en0:wiredEthernet`, and **none wrote anything after the cut** (0 of 48 `loss` rounds). Frame 16,
the one in flight at the cut, was whole in every round: the cut began at its first byte and its last arrived before
the address went (`resume_ms` 0.0–1.0 is that frame, not a resumption).

* **N1 holds**: every control round `done`, 64/64, one connection, 1.024 bytes in per byte needed.
* **N2 is refuted, by construction**: no monitor on either runner lists a `feth` interface, so none speaks when one
  goes (the amendment's case). The monitor's silence is the fixture's — Network.framework does not count a fake
  Ethernet as a path the default or a typed monitor reports — not a reading of what it does for Wi-Fi.
* **N3, N4** cannot be read: neither arm ever got the word it acts on. **N5** has no data. **N6 holds**, and so the
  check does not split heard from dropped here: with no word, an arm that heard and one that did not behave alike.

**Verdict, with its scope.** The page's third outcome: on this fixture the path monitor stays silent for the loss, so
**nothing is decided between reconnect and migrate on the monitor's word**, and handover is not shown (§1). What the
run does show (*measured*, two macOS runners, loopback, a `feth` address deleted): the OS tells the client of the loss
at its **first send after it**, as `EADDRNOTAVAIL`, under a tenth of a second here at a 100 ms pace — Safari's own
pattern on the same runners (apple-network-change.md §2, *measured*) seen from our own socket. A client that acts on
that failed send (the switch client's `stall` trigger) does not need the monitor at all on this fixture; whether it
then moves or re-dials is the follow-up row's to measure. On an iPhone the monitor watches Wi-Fi and cellular, which
this runner cannot remove (*theory*); whether and when it speaks there stays unmeasured.

**Done about it the same day.** A follow-up measurement and its review: both arms with `--trigger stall` on this
fixture, its predictions in §The failed send as the word, pushed first.

**For the owner, in plain words.** We asked which of three ways our own app's connection should use to survive an
iPhone dropping Wi-Fi. On Apple's test machines in the cloud we can remove a network address under a live
connection, but not a real Wi-Fi radio, and Apple's network watcher does not even see the fake network card we use,
so it never said "the network changed". Both of our two quinn-based ways therefore sat waiting for a word that never
came, and the third way (Apple's own built-in handover) cannot be shown without a second real network such as
cellular. What did work, every time: the moment our app tried to send after the address vanished, the system refused
the send within a tenth of a second. That refusal is a signal we can act on without Apple's watcher, and the next row
tests both of our ways acting on it. Nothing here is a time an iPhone would show.

## The failed send as the word (pre-registered 2026-12-25, before its first counted run)

*By the session that runs it, at the commit the result cites; the page above stands as written.*

**The decision.** On Apple's system, with the loss heard only at a failed send (`EADDRNOTAVAIL`, the Results above),
does our client keep the reader's frames by **migrate** (the same connection rebound on that send) or **reconnect** (a
new connection on it)?

| outcome | leads to |
| --- | --- |
| both keep every frame, one connection for migrate, two for reconnect | migrate on the failed send is the native client's way on Apple's system (one connection, no handshake), reconnect its fallback |
| migrate fails (a frame lost, refused, closed, timeout) where reconnect does not | reconnect on the failed send; why migrate failed is the next measurement |
| reconnect fails where migrate does not | migrate on the failed send, reconnect not kept as its fallback here until its failure is read |
| both fail | the failed send alone does not carry the reader's frames on this fixture; why is the next measurement |
| the check acts | void: an act the rows cannot tie to the failed send |

**What changes from the Protocol above, and nothing else.** The fixture, the job, the server, the 64 frames, the cut at
frame 16's first byte, the counts (6 rounds a cell an arm, 2 checks an arm, 28 a runner), seed 1225 and both runners
are as above. (1) **Both arms run `--trigger stall`**: a failed send on the current socket, a closed connection or
300 ms with a frame owed and no media byte is a change (the switch client's existing trigger; no new code acts).
(2) **The check** is each arm under `loss` with the trigger set back to `os`, the monitor's, which acted on nothing in
the first run; it must act on nothing again. (3) **Every round runs the path monitor** (`--monitor`, its lines logged; it
acts only under `os`) and **the routing socket's lines**: `route -n monitor` as one more child, `--watch`, each line a
`watch` row stamped by the client on arrival and never acted on. (4) The run prints in `where.txt` whether `route -n
monitor` writes through a pipe at once: an alias added and removed on `lo0` while it runs.

**The cut's clock.** The first run knew the cut only within the `ifconfig` command's 41–182 ms (its start, `switch`;
its exit, `switch_exit`), and its "93–113 ms" to the failed send is the 100 ms pace: the refusal comes 0.1–0.8 ms
after the client's next send. Here the cut's instant is the first `watch` row starting `RTM_DELADDR` after `switch`:
the kernel's routing message for the address's removal as the client receives it (*theory*: written by the kernel at
the delete, through `route` and a pipe in well under a millisecond; `route`'s own stamp is `ctime`'s whole second, so
not used). Every wait below is read from it; a `loss` round without that line keeps its other readings and gives no
wait.

**What is read** (`rounds.py`, one line a round, the first run's columns kept): `deladdr_ms` (the `RTM_DELADDR` line
after the command's start), and from it `send_error_ms` (the first failed send), `change_ms` and its reason (the
`change` row's first word), `acted_ms` (the move, or the dial of connection 1), `next_whole_ms` (the first frame
whole after the change); the end, frames whole of 64, `sent_per_needed`, connections.

**Predictions** (*theory*).

* S1 (`none`, both arms): `done`, 64/64, one connection, no change row, `sent_per_needed` ≤ 1.035. A miss voids that
  runner's other cells.
* S2 (`loss`, the cut's clock): an `RTM_DELADDR` line in every round, after `switch`; the first failed send within
  one pace of it (≤ 110 ms), at the client's next send. Refuted if 2 or more of a runner's 12 `loss` rounds have no
  such line: the waits are then the command's, as in the first run, and say so.
* S3 (`loss`, `migrate`): one change, `send_error`, a `move`, one connection, `done` 64/64, `sent_per_needed` ≤ 1.035.
  Refuted if 2 or more of 6 end otherwise.
* S4 (`loss`, `reconnect`): one change, `send_error`, a dial of connection 1, `done` 64/64, two connections;
  `sent_per_needed` up to one frame's bytes over S3's (the frame in flight asked again, 1/64). Refuted as S3.
* S5 (`loss`, between arms, the runner's times only): `acted_ms` alike (the same failed send), `next_whole_ms` of
  `reconnect` above `migrate`'s by its handshake, a few ms on loopback; no verdict hangs on it.
* S6 (the check, `os`): no change row, no move or dial, the failed sends logged, the 40 s timeout at 17/64 as the
  first run. Any act voids the run.

**What voids a round.** As above: the client not starting, or the server restarting. A run whose `where.txt` shows
no `route -n monitor` line within 1 s of the `lo0` alias's change is void (the clock unread), amended here, and rerun.

### Results (CI run 51852222729 at `f15e61609`, 2026-12-25)

**Fixtures.** As the first run: `macos-15` (15.8.3) and `macos-26` (26.7.3), GitHub's arm64 runners; release builds;
64 frames of 128 KiB random bytes; loopback, no shaping; 28 rounds a runner in seed 1225's order, none voided (the
server logged no error or restart). The section was pushed at `61b20bb91`, before the job's first run. Rows:
[`rows/send-error-macos-15/`](../../../lab/native-change-on-apple/rows/send-error-macos-15/),
[`rows/send-error-macos-26/`](../../../lab/native-change-on-apple/rows/send-error-macos-26/): `rounds.tsv` is
`rounds.py` at the results commit over the run's rows (it now finds a failed send from the cut's start, not only
after the `RTM_DELADDR` line, which one round's send preceded); the run's own is `rounds-run.tsv`. The clock check
passed on both runners: `route -n monitor` wrote `RTM_NEWADDR` and `RTM_DELADDR` for the `lo0` alias into a file
before it was killed (`where.txt`). One client on loopback: the runner is nowhere near saturation, and no time here is
a phone's.

| cell (each runner) | rounds | end | frames whole | `sent_per_needed` | conns | change | failed sends |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `none`, both arms, `stall` | 6 + 6 | `done` 12 of 12 | 64/64 | 1.024 | 1 | 0 | 0 |
| `loss`, `migrate`, `stall` | 6 | `done` 6 of 6 | 64/64 | 1.025 | 1 | 1, `send_error`, a `move` | 1 |
| `loss`, `reconnect`, `stall` | 6 | `done` 6 of 6 | 64/64 | 1.025 | 2 | 1, `send_error`, a dial of conn 1 | 1 |
| check: `loss`, both arms, `os` | 2 + 2 | `timeout` 4 of 4 | 17/64 | 1.026 | 1 | 0 | 65 |

The same on both runners, round for round (*measured*). **The waits, from the `RTM_DELADDR` line** (*measured*, the
runner's clock, both arms interleaved):

| runner | `RTM_DELADDR` after the command's start | its line to the failed send | failed send to the act | act to the next frame whole, `migrate` / `reconnect` (median) |
| --- | --- | --- | --- | --- |
| `macos-15` | 23–50 ms | −0.0 to 75 ms | 0.3–0.8 ms | 5.4 / 2.3 ms (1.7–71 / 1.5–3.3) |
| `macos-26` | 28–68 ms | 32–68 ms | 0.2–0.4 ms | 2.1 / 3.3 ms (1.4–3.8 / 1.9–4.0) |

* **S1 holds**: every control `done`, 64/64, one connection, 1.024.
* **S2 holds**: an `RTM_DELADDR` line in all 16 `loss` rounds of each runner, and the first failed send within one
  pace of it, at the client's next datagram out: mostly the next paced ask, in two `macos-15` rounds a datagram quinn
  sent at once (the failed send 0.0 and 0.1 ms from the line). The first run's "93–113 ms" was the pace; the loss
  itself reaches the routing socket 23–68 ms into the `ifconfig` command.
* **S3 and S4 hold**: one change each, on the failed send, then every frame whole; migrate on one connection,
  reconnect on two. Reconnect's bytes are migrate's, 1.025: the failed datagram's frame was asked again on the new
  connection before any of its bytes were sent, so nothing came twice (*derived*, from the rows: no `again` row).
* **S5**: the act follows the failed send by under 1 ms in both arms. Reconnect's extra handshake does not show on
  loopback: the medians differ by 1–3 ms in opposite directions on the two runners, and `macos-15`'s two migrate
  rounds at 71 ms waited for the next paced ask (their failed send was quinn's own datagram, not an ask). No verdict
  hangs on it, as predicted.
* **S6 holds**: under `os` the arms acted on nothing; the path monitor wrote nothing after the cut in any round of
  either runner, as in the first run.

**Verdict, with its scope.** The first outcome: on two macOS runners, a `feth` address deleted under a live connection
on loopback, **both arms keep every frame when they act on the failed send**, migrate on its one connection and
reconnect on two, at the same bytes. So **migrate on the failed send** is the native client's way on Apple's system
for this loss (one connection, no handshake), reconnect its fallback. Not shown here (*theory*, the review of the
first run lists them): a phone's real radio, a loss that leaves the address in place (sends succeed into nothing and
no failed send comes; then only the `stall` trigger's silence or quinn's timeout speak), a real round trip, NAT
rebinding, and whether the server accepts a migrated path behind a carrier's NAT.

**For the owner, in plain words.** When the test Mac's network address disappears, the system refuses our app's very
next packet; we tried both of our ways of reacting to that refusal. Both worked every time on both Mac versions: every
image arrived whole, with no extra data. Moving the existing connection to the other network (migrate) uses one
connection instead of two, so it is the one to build first, with a fresh connection as the fallback. This is a test
machine, not an iPhone, and the times are not a phone's; a Wi-Fi that goes quiet without losing its address is a
different case this run cannot show.
