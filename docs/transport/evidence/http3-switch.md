# Does a page's HTTP/3 `fetch` in progress survive a Wi-Fi switch, on a server that accepts a moved connection?

*Pre-registered 2026-12-22 by the queue row that owns question (3) of [`switch-event-order.md`](switch-event-order.md),
before any run of this study. Behaviour only: no time here is a phone's.*

## The decision

The transport design keeps a phone cell for HTTP/3 only if HTTP/3 could carry a reader's bytes across a network change
where WebTransport cannot ([`switch-event-order.md`](switch-event-order.md) question (3), quoted there).

| outcome | what it leads to |
| --- | --- |
| **No**: the fetch fails at a switch in most rounds, or lives only by never moving | HTTP/3's phone cell is closed: it has no advantage at a switch |
| **Yes**: the fetch carries on through both switches, its connection moved at the server | the cell stays, in its smallest form: a body fetched over HTTP/3, nothing more |
| a mix | the count per direction, and the cause read from the rows; the cell stays only for the direction that carried |

## Chromium's source (*theory*)

At `c3980b7950b4`, the snapshot's `got_revision`, as in [`switch-event-order.md`](switch-event-order.md).

* **On, on Android, by default.** `net/base/features.cc`: "`// Network-change migration requires NetworkHandle support,
  which are currently only supported on Android`" and, under `#if BUILDFLAG(IS_ANDROID)`, "`kMigrateSessionsOnNetworkChangeV2Default
  = base::FEATURE_ENABLED_BY_DEFAULT;`". `net/quic/quic_context.h` reads it: "`bool migrate_sessions_on_network_change_v2 =
  base::FeatureList::IsEnabled(features::kMigrateSessionsOnNetworkChangeV2);`". The other knobs are off by default there:
  "`bool migrate_sessions_early_v2 = false;`", "`bool migrate_idle_sessions = false;`".
* **Which sessions.** The pooled HTTP sessions: `QuicSessionPool::OnNetworkDisconnected` calls
  "`session->OnNetworkDisconnectedV2(/*disconnected_network*/ network);`" and `OnNetworkMadeDefault` calls
  "`session->OnNetworkMadeDefault(network);`", each behind "`if (params_.migrate_sessions_on_network_change_v2)`"
  (`net/quic/quic_session_pool.cc`). WebTransport's session is not one of them: it has its own connected socket and no
  network observer ([`switch-event-order.md`](switch-event-order.md) §Protocol, Predictions).
* **Wi-Fi lost.** `QuicChromiumClientSession::OnNetworkDisconnectedV2` finds "`session_pool_->FindAlternateNetwork(disconnected_network)`"
  and then "`MigrateNetworkImmediately(QuicMigrationAttemptCause::kOnNetworkDisconnected, new_network);`"; with none it
  calls `OnNoNewNetwork`, which blocks the writer and starts a timer of `kQuicWaitForNewNetworkTimeoutParam`,
  "`base::Seconds(10)`" (`net/base/features.cc`).
* **Wi-Fi back.** `OnNetworkMadeDefault`: "`// Stay on the current network. Try to migrate back to default network
  without any delay, which will start probing the new default network and migrate to the new network immediately on
  success.`"
* **What refuses a move.** In `MigrateNetworkImmediately`: "`if (!migrate_idle_session_ && !HasActiveRequestStreams())`"
  closes with `QUIC_CONNECTION_MIGRATION_NO_MIGRATABLE_STREAMS`, and "`if (connection_migration_disabled_)`", set from
  "`config()->DisableConnectionMigration()`", closes with `QUIC_CONNECTION_MIGRATION_DISABLED_BY_CONFIG`. A fetch whose
  body is still arriving is an active request stream. The server here does not disable migration: quinn-proto 0.11.19
  sends "`disable_active_migration: server_config.is_some_and(|c| !c.migration)`", and the server sets `migration(true)`.

## The server, and what it lacks

The product has no HTTP/3 `GET` path: its server takes WebTransport's `CONNECT` only (wtransport-proto 0.7.2's
"`':method' is not CONNECT`"). So `lab/http3-get` is a stand-in for isolating the question: the workspace's patched quinn,
the QUIC stack series-server runs, with `migration(true)` as series-server sets it, h3 0.0.8 over h3-quinn 0.0.10 for
HTTP/3, quinn's transport defaults (not series-server's tuning). It answers every `GET` with one body of 60 parts of
100 KB, one a second (`access-control-allow-origin: *`), and prints each connection's peer address at its start, at every
change (read every 200 ms) and at its close. It lacks the product's series, envelopes, asks and controller: it shows
whether the connection moves, not what a reader would wait.

## Protocol

The data-off cell as run for [`switch-event-order.md`](switch-event-order.md) (`emulator_switch.sh`, `MOBILE_DATA_ALWAYS_ON=0`,
`SOCKETS=1`, `--fill 60 --pace 1000`, Wi-Fi off at 8 s and on at 20 s of each round, arm `built`), with `H3=1`:

* `http3-get` on the host's loopback, port 4443, the WebTransport server's test certificate; its rows `h3-path.jsonl`.
* Chromium told QUIC for that origin and that key by its command line: `--origin-to-force-quic-on=10.0.2.2:4443
  --ignore-certificate-errors-spki-list=<the key's SHA-256>`. The first also admits the unknown root
  (`quic_session_pool.cc`: "`hostnames_to_allow_unknown_roots = HostsFromSchemeHostPorts(params_.origins_to_force_quic_on);`").
  No TCP listens on 4443: a fetch that left QUIC would fail, not fall back.
* The page fetches `https://10.0.2.2:4443/body` beside the WebTransport fill as soon as it loads (`page.js` `readBeside`),
  records when each part of the body landed and how the fetch ended, and aborts it at 150 s.
* 20 rounds: 20 switches each way. Per switch (`handover.py summary` with the third file, `h3_verdict`): `carried` (no error
  before the next switch), `failed` (an error before it), `ended` (the body was done before the switch), the parts that
  landed after it, and the server's peer-address changes in its span (`moves`, with the 2 s clock slack the WebTransport
  verdict uses). WebTransport's outcome per switch is read beside it as before (`moved`, `died`, `kept`).

**Predictions** (*theory*, from the source above):

* Wi-Fi lost: the fetch is `carried` with one move at the server, unless the cellular network takes longer than 10 s to
  come up after Wi-Fi goes (with the setting at 0 it is not kept up while Wi-Fi is default); then `failed`. WebTransport
  `died`, as in every earlier run.
* Wi-Fi back: `carried`, with one move at the server (the probe of Wi-Fi, then the move). WebTransport `died` at the
  cellular network's teardown, about 30 s later.
* Every round's body whole: 6 144 000 bytes, one connection a round.

**What refutes them:** a `failed` switch, a `carried` one with no move (the fetch never left its first network: then it
lived only because that network lived), or more than one connection in a round (a new connection, not a moved one).

| result | verdict |
| --- | --- |
| 20 of 20 `carried` with a move, each way | **yes**, on this fixture |
| `failed` in most switches of a direction, or `carried` only without moves | **no** for that direction |
| anything else | each switch reported as it fell; the decision says which direction, with the count |

A void round (not started on Wi-Fi, or no result in its budget) is reported and not rerun. A run before this page's
commit, or one that fails in setup before round 0, is not counted.

**Fixtures and limits.** One GitHub `ubuntu-24.04` runner (the one-run workflow `android-emulator-http3.yml`, at `77730d9ae`); `android-36` x86_64 emulator, its NAT (the server sees one
address for both networks; a move shows as a new port); Chromium 162 from the snapshot builder (revision `1779747`), not
Google Chrome and not the phone's 158; a build that is not official may apply Chromium's field-trial testing config,
whose QUIC entries at this revision (`testing/variations/fieldtrial_testing_config.json`: `QUIC` with "`client_connection_options":
"5CID"`, `QuicEnablePortMigration` disabled, `EnableQuicV6ToV4Migration`) touch none of the switches above. The emulator's cellular linger is 30 s;
the phone's is unread. A body paced at one part a second keeps the stream active at every switch; a reader's idle
connection would close on any switch (above), and is not tested.

Rows: `http3-switch/2026-12-22/`.

## Results (2026-12-22, *measured*, behaviour only)

Run 51090661680 at `72d573d11` (this page pushed at `5a014bb48` before it), 20 rounds, none void; rows
[`http3-switch/2026-12-22/`](http3-switch/2026-12-22/). A second run (51100456294, started by the push of the rows at
`2a1357ceb`) was cancelled in setup and is not counted.

| switch | HTTP/3 fetch | its connection at the server | WebTransport beside it |
| --- | --- | --- | --- |
| Wi-Fi lost | `carried` 20 of 20 | one move in each (a new port) | `died`, one re-dial, 20 of 20 |
| Wi-Fi back | `carried` 20 of 20 | one move in each | `kept` 20 of 20 (below) |

Every body ended whole, 6 144 000 bytes, no error, with at least 721 parts landing after each switch. Each move came
after its switch by the two clocks (the emulator's 589 ms behind the host's, `clocks.txt`). 42 peer rows: two
connection starts and the 40 moves.

**Read as pre-registered, with one correction to the reading tool.** `summary.txt`, as run, counted 0 connections in 18
rounds: Chromium carried rounds 1–19 on one connection (19 requests; round 0's timed out idle), and the verdict took
only connections that began in the round. `h3_verdict` now takes the connection that carried the round's request, and
the return's span ends with the round (else a reused connection's later moves landed on it); both have tests whose
mutants fail. `summary-h3.txt` is the same rows read by the corrected tool. No outcome changed: every switch read
`carried` both ways; only the connection count and the moves were misread.

**Not as predicted: the cellular network never went down.** `watch.jsonl` shows cellular up in 792 of 793 readings.
`connectivity-after.txt` names why: a background app (the system image's search app) held a `REQUEST` for `CELLULAR`
through the run, released and registered again every few minutes; `mobile_data_always_on` read 0 throughout. So:

* Wi-Fi lost found cellular already up, and the fetch took `MigrateNetworkImmediately`'s path. The path where no
  alternate network exists yet (`OnNoNewNetwork`, 10 s) was not exercised.
* WebTransport was `kept` at every return, not killed at the cellular network's teardown 30 s later: there was no
  teardown. The same app's request covers the one return of 20 that `switch-event-order.md` saw not closed (*measured*,
  read after this run): that run's `connectivity-after.txt` logs its `REQUEST` for `CELLULAR` (id 233) registered at
  13:55:58.8 and released at 14:00:11.6 UTC, the emulator's clock; round 2 of `built` ran 13:58:42 to 13:59:44 by the
  host's (1.1 s ahead, its `clocks.txt`), inside it; `watch.jsonl` shows that cellular network (110) up from the reading
  after the request (13:55:59) to 14:00:57, gone at 14:01:00. The log names no other `REQUEST` for `CELLULAR` in between.
* HTTP/3's move at the return does not depend on that teardown: by source it is `OnNetworkMadeDefault`'s probe of the
  new default, and each return here had a move while cellular still lived.

## Verdict

**Yes**, on this fixture: a page's HTTP/3 `fetch` with its body arriving survived 20 of 20 switches each way, its
connection moved at the server each time (Chromium 162 snapshot, Android 16 emulator, a quinn server with migration on,
cellular up throughout). HTTP/3's phone cell stays, in its smallest form: one body fetched across a switch, with the
server's peer row beside it. Not shown here: a switch where the alternate network is not yet up (shown since, below: §No cellular network up at the
drop); an idle connection (closed
on any switch, by source); Google Chrome or the phone's 158; any time a reader would wait.

For the owner: on the Android emulator, a download over HTTP/3 kept going through every Wi-Fi drop and return, 40 of
40; the browser moved the connection itself and the server accepted it. The WebTransport session beside it died at
every Wi-Fi drop, as before. So HTTP/3 downloads have a real advantage at a network switch and are worth trying on your
phone, where the one thing this test could not show is a drop with mobile data not yet connected.

## No cellular network up at the drop (pre-registered 2026-12-22)

*Pre-registered 2026-12-22 by the queue row that owns the review's M1, before any run of it. Behaviour only.*

**The decision.** The run above never met the drop the phone meets: cellular was up at every Wi-Fi loss, so the fetch
took `MigrateNetworkImmediately`'s path. With the setting at 0 the phone keeps no cellular network while Wi-Fi is default
(*theory*, `switch-event-order.md`), so its drop finds no alternate network and takes `OnNoNewNetwork`'s 10 s wait.
This section decides whether the fetch survives that drop.

| outcome | what it leads to |
| --- | --- |
| **Carried**: 20 of 20 counted drops `carried`, each with one move | the verdict above holds for the phone's drop on this fixture; "cellular up throughout" leaves its scope |
| **Failed**: `failed` in most counted drops | HTTP/3's cell keeps only the return; the design line says the drop is lost when cellular is not yet up |
| anything else, or under 10 counted drops | each drop reported as it fell, the cause read from the rows; the design line unchanged, the question open |

**Protocol.** The cell above unchanged but one step, `CELLULAR_HOLDERS_OFF=1` (`emulator_switch.sh`): before the default's
probes and round 0, every package that `dumpsys connectivity` shows holding, or logged holding, a `REQUEST` for
`CELLULAR` alone (`emulator_networks.py holders`: not a `LISTEN`, not the system's `BACKGROUND_REQUEST`) is disabled with
`pm disable-user --user 0`, each with its answer in `cellular-holders.txt`; then about 2 minutes at most waiting for cellular to go,
its state logged before round 0. A drop is **void** unless the last `watch.jsonl` reading before it (page time less
`clocks.txt`'s offset) has Wi-Fi the default and no cellular network (`rounds.jsonl` `at_drop`, `drop_void`). A void
drop is reported and not counted; its round's return is still read. The return is counted as before. 20 rounds.

**Predictions** (*theory*, from §Chromium's source above):

* Wi-Fi lost: no alternate network, so `OnNoNewNetwork` blocks the writer and waits up to 10 s. The emulator brought its
  cellular network up and made it default 0.6 to 1.8 s after Wi-Fi went in every earlier probe (`default-switch.jsonl`
  of the four earlier runs; whether cellular was down before those probes is not read), inside the wait: the fetch is
  `carried` with one move at the server, later after the drop than above. *Failed* if cellular takes longer than 10 s.
  WebTransport `died`.
* Wi-Fi back: `carried` with one move, as above. WebTransport `died` at the cellular network's teardown, about 30 s
  later, now that nothing holds it.
* Every counted round's body whole, 6 144 000 bytes.

**What refutes them:** a counted drop `failed`, or `carried` with no move; a return `failed`. The verdict reads
`summary-h3.txt` as above, over the drops `rounds.jsonl` does not void.

**Fixtures and limits.** As above. Disabling an app is not the phone's state: the phone's apps may hold cellular
requests of their own, which the phone's own reading would show. A reading is taken about every 2 s, so a cellular
network brought up in the 2 s before a drop is missed by the check. The time cellular takes to come up is the
emulator's, not a carrier's.

Rows: `http3-switch/2026-12-22-no-cellular/`.

### Results (2026-12-22, *measured*, behaviour only)

Run 51103658323 at `2b89e601a` (this section pushed at `73966e23c` before it), 20 rounds; rows
[`http3-switch/2026-12-22-no-cellular/`](http3-switch/2026-12-22-no-cellular/). The image's `mobile_data_always_on` read 1
and was set to 0 (`always-on.txt`); one package held a `REQUEST` for `CELLULAR`, the search app, and was disabled
(`cellular-holders.txt`); cellular was down before round 0 (`driver.log`). No drop void: the last reading before each
had Wi-Fi the default and no cellular network (`rounds.jsonl`), and each round brought up a new one (ids 107 to 145).

| switch | HTTP/3 fetch | its connection at the server | WebTransport beside it |
| --- | --- | --- | --- |
| Wi-Fi lost, no cellular up | `carried` 20 of 20 | one move in each | `died` 20 of 20 |
| Wi-Fi back | `carried` 20 of 20 | one move in each | `died` 20 of 20 |

Every body whole, 6 144 000 bytes, no error, at least 319 parts after each switch; one connection a round, 40 moves
(`summary.txt`, `handover.py summary` at the run's commit; reproduced). *Derived* by the two clocks (the emulator's
1 200 ms behind, `clocks.txt`): each drop's move 333 to 543 ms after the page stamped it, against 206 to 433 ms with
cellular already up above; the first reading with a cellular network 0.6 to 1.9 s after it (readings 2 s apart); each
return's move 4.1 to 4.8 s after it. The cellular network was gone about 35 s after the return (rounds 0 to 2: 34.8 to
36.3 s), and WebTransport's return `died` with it, as predicted, unlike the run above.

What the rows do not show: which of Chromium's paths took the drop. That cellular was absent at the last reading (at most
about 2 s before) and new each round is *measured*; that the fetch therefore met `OnNoNewNetwork`'s wait is *theory*.

### Verdict

**Carried**, on this fixture: with no cellular network up when Wi-Fi went, a page's HTTP/3 `fetch` with its body arriving
survived 20 of 20 drops and 20 of 20 returns, its connection moved at the server each time. The verdict above holds for
the drop the phone meets, on the emulator, whose cellular network comes up within 2 s; a carrier's slower than 10 s is
not shown, nor any time a reader would wait.

For the owner: the earlier emulator test had mobile data already connected when Wi-Fi went, which your phone does not.
This time a background app that kept mobile data up was switched off, so each Wi-Fi drop found no mobile network
and the phone had to bring one up. The HTTP/3 download still kept going every time, 20 drops and 20 returns; the
WebTransport session died at both. On a real phone the one open question is a mobile network that takes longer than
10 seconds to connect, where by Chromium's source the download would fail.

