# The page kept whole, built once on Android: does the smallest app do what was counted?

*Protocol pushed 2026-12-26 by one session before any counted run; the results below it are added as they land.
Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (an emulator or a runner shows behaviour and
order; no time from one is a phone's, and times are quoted only between arms interleaved on one machine).*

## The decision

[`page-kept-whole.md`](page-kept-whole.md) says, by reading and counting, that the app that keeps our page whole and
makes only the transport native is about 285 lines of Rust and 120 of Kotlin, and that no line of the page's network
code changes. This trial builds §6 steps 2 to 5 of that page as lab code.

| outcome | leads to |
| --- | --- |
| it does what steps 2 to 5 list, near those counts | the count and the list are facts, and the S23 is next |
| it does not | the step that grew, by how much, and what the page must change |

**Step 1 is not built here** (the server naming a series on a raw QUIC connection). The lab's present way is used: the
server serves one series, `--series`, and the transport file names it by being the only one.

**Predictions** (from `page-kept-whole.md`, *theory*), each with what refutes it:

* The relay as a library, with a start and a stop, leaves `lab/loopback-relay`'s own runs as they were. *Refuted* if a
  fill or the asks of `run.sh` stop being exact through it.
* The page's two doors refuse a dialler without the launch's key: the page server without the cookie, the relay
  without `key=` in the upgrade's query; the web view's own page loads. *Refuted* if a raw request from another
  Android user (`adb shell`, uid 2000) is answered, or if the page fails to load with the key (the WebView does not
  send the cookie to its loopback origin, on a page load, a module worker's import or a fetch).
* With the server's UDP dropped, the relay gives up QUIC at 1 s and carries the same frames over the server's
  WebSocket; the network is remembered, so the next session on it does not wait. *Refuted* if the first frame waits
  near quinn's 30 s, if a frame differs, or if the second session waits the deadline again.
* At a change of the default network the relay ends every page session and the page re-dials and asks again what it
  is owed (the rule `RECONNECT-KEEPS-DEAD-WIFI` kept: every owed frame asked on the new connection; here the page's
  own downloader asks it, and no old connection is kept). *Refuted* if a slice asked after Wi-Fi is lost with mobile
  data up does not paint, or paints only after a QUIC idle timeout.
* The app sent home for 60 s and brought back shows the page as it was and answers the next ask. *Refuted* if not.
* Counts: Rust near 285 for the shared library and about 20 for the JNI, Kotlin near 120. *Refuted* past about
  1.25 × either.

## Protocol

*Fixtures.* `scripts/demo-series.sh`'s first set, `dbts_a1` (the `link-ring-lean` workflow's series), served by
`series-server --raw-quic --websocket` on the runner; one API 36 x86_64 Google APIs emulator on GitHub's
`ubuntu-24.04` runner with its own WebView; the runner's host reached at `10.0.2.2`. On the host, the relay's own
checks use `gen_live_cell_fixture.sh`'s 64 frames of 256 KiB. No phone; the emulator's "mobile data" is its emulated
radio, its Wi-Fi the emulated access point (`lab/session-survival/emulator_networks.py` reads the default).

*The relay on the host* (`lab/page-whole/relay_checks.sh`, root for one `iptables` rule): `run.sh` of
`lab/loopback-relay` (one round, one cell, 200 Mbit/s 20 ms), then: an upgrade with no key, a wrong key, the key
(403, 403, 101); a 64-frame fill over QUIC; the server's UDP port dropped, two fills on one relay (the first by 3 s,
the second by 0.9 s, both the same bytes as over QUIC); the relay given no pin, refusing the lab's certificate.
Mutants, each a one-line edit that must fail a named check: the key not checked; the deadline at 30 s; the network
not remembered.

*Added 2026-12-26 after the setup run (51903142548, one round, not counted), before the counted run:* the setup run's
background visit showed the relay's QUIC connection ended by quinn's 30 s idle timeout while the page sat quiet, so the
next ask paid a re-dial. The relay now pings every 15 s (*theory*: Chromium's QUIC pings an idle connection with open
streams at 15 s, `kPingTimeoutSecs`, not read here at a tag), and the host checks gain one: a fill, 40 s quiet, then
frame 0 asked on the same session, with its mutant (no ping). The setup run also found the doors' no-cookie requests
unread (a shell variable unset): fixed, nothing else changed.

*The app on the emulator* (`.github/workflows/page-whole-android.yml`, `lab/page-whole/android/run.sh`), rounds
interleaved in a seeded order:

1. **fill**: the page's check, `?check=1&deadline=300`: every frame exact and drawn.
2. **on demand**: `?check=1&deadline=300&preset=on-demand`: the check's on-demand steps, every frame exact.
3. **doors**: while the page is open, from `adb shell` (another user): `GET /client/viewer/index.html` and
   `GET /wt/dev-transport.json` on 47200 with no cookie, a WebSocket upgrade on the relay's port with no key: each
   refused (403); the same three with the right cookie or key are answered only when given by the app. The relay's
   port is read from `/proc/net/tcp` by the app's uid.
4. **UDP dropped**: the server's UDP port dropped on the runner, then the **on demand** visit: exact, and the
   first picture's time (drive.js's `first`, from the page's load to frame 1 painted) beside the same visit with
   UDP passing, interleaved; and the relay's log naming the WebSocket.
5. **Wi-Fi lost**: the page on demand, frame 1 painted, Wi-Fi disabled with mobile data up, slice 20 asked; Wi-Fi
   back, slice 40 asked: each painted, the relay's log naming the change.
6. **Background**: the page on demand, its first steps, the app sent home for 60 s and brought back, the middle
   slice asked: painted.

Mutants on the emulator, each an APK built with one edit: the cookie never set (the page must fail to load: the check
times out with nothing drawn); the network callback not registered (step 5's slices: what happens is recorded, not
predicted; the relay's socket is unbound and the kernel may reroute it, so it may recover through the server alone).

*Counts.* At the commit named in the result, lines not blank and not comments, Rust cut at `#[cfg(test)]`, by the
commands of `page-kept-whole.md` §4. The lab's visits (`Lab.kt`) are counted apart from the app.

## Results

### The relay on the host (measured, this container, 2026-12-26)

At `2531bcf82`'s relay (the page pushed with it; run after the push). Raw rows: `lab/page-whole/rows/relay-host/`.
One Linux container, loopback, the release build; no link impairment but `run.sh`'s own.

| check | got |
| --- | --- |
| `lab/loopback-relay/run.sh`, one round, 200 Mbit/s 20 ms: the page's `ws` client through the relay beside its own WebTransport | fill 128 of 128 and asks, checksums equal to WebTransport's (3692639247, 1876743049): unchanged |
| upgrade with no key, a wrong key, the key | 403, 403, 101 |
| 64-frame fill over QUIC | 64 frames, SHA-256 `0a7cb7f6…` |
| UDP dropped, first fill on a new relay | the same SHA-256; first frame at 1033 ms from the dial (the 1 s deadline, then TCP and TLS on loopback) |
| UDP dropped, second fill on the same relay | the same SHA-256; first frame at 31 ms: the network remembered, one `no QUIC answer` line in the log |
| the relay with no pin against the lab's certificate | refused (`UnknownIssuer` in its log), no frame |

Mutants (`mutants/summary.txt`), each one line, each failing the check named: the key not checked fails
`key-none` and `key-wrong`; the deadline at 30 s fails both UDP-dropped fills and the once-asked count; the network
not remembered fails the second fill and the count. The CA path is shown only refusing; a server with a real
certificate is step 1's (the deployment), not run here.

### The app on the emulator (measured, run 51905674466 at `9eac7216b`, 2026-12-26)

Three rounds, the seven visits of each in its seeded order. Fixtures: `dbts_a1` (56 frames, HTJ2K), one API 36
x86_64 Google APIs image (`BE2A.250530.026.F3`), its own WebView 133.0.6943.137, SwiftShader; one `ubuntu-24.04` runner.
Raw rows: `lab/page-whole/rows/counted-51905674466/app.jsonl`. Every row below is behaviour or an order between arms
interleaved on that runner; none is a phone's time.

| visit | 3 rounds | what shows it |
| --- | --- | --- |
| fill (the page's check) | 56 of 56 exact, 3 of 3 | the check's `received` and `exact`; the relay's log's last 40 lines (all `run.sh` keeps) hold no `no QUIC answer`; no session's `opened` line is among them, so QUIC rests on that absence |
| on demand (the check's on-demand steps) | 3 of 3 asked, 3 exact, 3 of 3 | the same |
| doors, from `adb shell` (uid 2000) while the page is open | **403** at both doors, 3 of 3: the page and the transport file with no cookie or a wrong one, the relay's upgrade with no key or a wrong one | the app's two listening ports found by its uid (10216) in `/proc/net/tcp`; the page itself loaded and filled, so the web view sent the cookie on the load, the module imports, the workers and the fetches |
| UDP dropped, on demand | exact, 3 of 3; the relay's log: `no QUIC answer in 1s`, then the server's WebSocket | |
| UDP dropped, first picture (drive.js, from the page's load to frame 1) | 2673, 2529, 2483 ms against 1268, 1456, 1187 ms with UDP passing: medians 2529 and 1268, about 1.26 s more | the 1 s deadline, then TCP, TLS and the WebSocket's upgrade to the runner |
| Wi-Fi lost with mobile up, then back | slice 20 painted after the loss (156, 208, 258 ms from the ask), slice 40 after Wi-Fi's return (465, 355, 306 ms), 3 of 3 | the relay's log: each change ended the page's session ("the network changed") and the page re-dialled: three sessions a visit |
| background 60 s, then the middle slice | painted, 3 of 3, but at 1544, 2126, 2073 ms from the ask, against 156 to 465 ms for the change visits' asks | the relay's QUIC ended by its idle timeout while the app was frozen (`connection lost: timed out`), read only when the page's ask failed on it; the page then re-dialled |

**The app's mutants** (run 51908043342 at `391cd450b`, one round, the counted run's own mutant steps having failed to
start: the last server still held its port, and the first edit was left in for the second; fixed, nothing else
changed; rows `lab/page-whole/rows/mutants-51908043342/`). The cookie never set: the page's load answered 403 and the
check timed out with nothing drawn, so the cookie is what lets the page in. The network callback not registered: slices
20 and 40 still painted (100 and 317 ms) on the visit's one relay session, never re-dialled. On this emulator noticing
changes nothing visible: its Wi-Fi and its radio leave through one NAT to the runner, so the server sees no new path,
and the relay's unbound socket follows the new default route. What noticing gives on a phone, where the address
changes, is the S23's to show.

**Isolation was not shown.** `crossOriginIsolated` was false on every visit: this WebView did not give the allowlist's
isolation (the `link-ring-lean` workflow installs a Chromium snapshot for it). The product starts without it
(`client/transport/consumer.test.mjs` `aPageNotIsolatedStarts`), which is what ran here.

**The return's cost is a defect of the relay** (derived from the log's order): the dead connection is noticed only at the
next ask, so the reader's first ask after a return waits a dial. Its fix: §The return's fix.

### Counts (derived, at `9eac7216b`)

By `page-kept-whole.md` §4's rule and commands, the Rust after `rustfmt`'s defaults as the estimate's 220 was. For
Rust: `git show 9eac7216b:<path> | sed '/^#\[cfg(test)\]$/,$d' | grep -vcE '^\s*$|^\s*//'`; for Kotlin:
`grep -vcE '^\s*$|^\s*(//|/\*|\*)'`.

| part | estimated | built | where it grew |
| --- | --- | --- | --- |
| Rust, shared: `lab/loopback-relay/src/lib.rs` | about 285 | **368** (1.29 ×) | the start/stop entry: about 10 estimated, 94 built (`Relay`, its state, `start`, `network_changed`, `stop`, the accept loop and the address parsing moved from the old `main`, whose 36 of CLI and loop the 220 held); the TCP path 43 against about 30 (its TLS and the web's roots share one 12-line `tls`); the deadline, the memory, the key and the change in `relay` 33 against about 23; the ping 2, the close-on-drop guard 6, the 403 5 |
| Rust, per system: `src/android.rs` (JNI) | about 20 | **54** | three entry points after `rustfmt`; the start's string arguments and its error path take 30 |
| Rust, the lab's: `src/main.rs` (the CLI) | in the 220 | 26 | |
| Kotlin: `MainActivity.kt` 74, `AssetServer.kt` 59, `Relay.kt` 9 | about 120 | **142** (1.18 ×) | the page server 59 against 36 + 3: its MIME table (13) moved in from the shell, and the made transport file and the cookie's parse (10); the shell 74 against 62 + 5 + 15 |
| Kotlin, the lab's visits: `Lab.kt` | not in the app | 82 | |
| the page (`client/`) | 0 | **0** | `git diff e97022228..9eac7216b -- client/` is empty |

## The return's fix (pre-registered 2026-12-26, before its counted run)

*The decision.* How the relay hands the page a live session at the return. The simplest form: the relay ends the
page's WebSocket as soon as the QUIC connection under it closes (`over_quic` waits on `connection.closed()` beside the
page's messages), so the page's session is already closed when the reader asks, and the downloader's rule that a
command after a closure re-dials (`client/transport/downloader.js` `live`) dials before the ask goes out, instead of
the ask failing first. No line of the page changes; nothing is removed but the failed ask. If the emulator refutes it,
the next form is the shell's `onResume` ending every session.

*Predictions (theory).* At the thaw quinn's idle timer is past due, so the relay's runtime closes the connection on its
first wake, before the page's ask has crossed the shell, the renderer and the worker. So, with the fix: (F1) the relay's
log has `ended: connection lost: timed out` for the page's first session **before** the return's
`from the page: {"op":"request_frame",...}`, and that ask is on a new session; (F2) the return's ask paints in under
700 ms, as the change visits' asks after a relay-ended session did (156 to 465 ms); without it (the parent): the ask on
the old session, then its failure, 1.5 to 2.1 s as above. *Refuted* if, in any fix round, the ask precedes the loss
(the timer not read before the ask: the `onResume` form is next), or the fix's time is not below its round's parent's.

*Protocol.* The workflow's `[return]` run: the `return` visit only, two relays built at one commit, the fix and the
parent (the fix with its `connection.closed()` arm taken out by `sed`: the same edit is the mutant), three rounds, the
two arms in an order seeded per round (`20261227 + round`), one APK built per visit. Read: the `after` ask's `ms` and
the relay's log order. On the host, `relay_checks.sh` gains `lost-ends-the-session`: a fill, the server's UDP dropped,
and the page's WebSocket must close within 90 s with no message sent (quinn's 30 s idle timeout after the last packet
heard; the rule drops only what reaches the server's port, so the server's retransmits still reach the relay and the
first try here closed at 45.2 s, past the 45 s first written: the bound was raised before any counted run); its
mutant is the same `sed`.

### Results (measured, run 51915619804 at `2f5a990f4`, 2026-12-26)

Fixtures as §The app on the emulator: `dbts_a1`, one API 36 x86_64 emulator (`BE2A.250530.026.F3`), WebView
133.0.6943.137, one `ubuntu-24.04` runner; the `return` visit, 60 s at home, then slice 28 asked. Arms in the order run:
fix, parent; parent, fix; parent, fix. Raw rows: `lab/page-whole/rows/return-51915619804/`. Behaviour and an order
between arms on that runner; no time is a phone's.

| arm | round 1 | round 2 | round 3 | the relay's log |
| --- | --- | --- | --- | --- |
| fix | 1555 ms | 1469 ms | 1534 ms | `ended: connection lost: timed out` 45.1 s after the page's last ask (3 of 3), **in the background**; the next session opened only at the return's ask, 16.5 to 16.7 s later; the ask on it alone |
| parent | 1470 ms | 1512 ms | 2022 ms | the ask on the old session at the return, the loss read in the same millisecond, a new session 0.6 to 0.8 s later, the ask again on it |

**F1 holds, and further than predicted:** the connection did not wait for the thaw. It ended while the app sat at home,
about 45 s after the page's last ask, as on the host (`lost-ends-the-session`, 45.0 s; the host check and its mutant:
`lab/page-whole/rows/relay-host-return-fix/`, and 10 of 10 on the runner). So the app's process ran in the background and
its pings went unanswered (*derived* from the log; why: the system's background firewall chain, read and seen in
§The return's dial). The failed ask is gone in 3 of 3.

**F2 is refuted.** The fix's times (median 1534 ms) are not below the parent's (median 1512 ms): above it in round 1,
below in rounds 2 and 3. What the reader waits for at the return is not the failed ask (it cost the parent 0.6 to
0.8 s of the page's own re-dial, by the log) but the new connection: in the fix's round 1, 0.24 s from the session's open
to the ask on QUIC, then 0.87 s to the frame's arrival from the server, on a connection with no history (*derived*:
which part of that 0.87 s is the new connection's congestion window is not split here). The change visits' 156 to
465 ms asked slices of another size, after a change that left the page awake; they are not this case's bound.
*Corrected 2026-12-26 (§The return's dial, run 51924264368):* the wait is **not** the new connection. Asked 2 s after
the return, the parent dials at the ask and paints in 151 to 252 ms; asked at the return itself, the same page with or
without a connection dialled ahead takes 1375 to 2061 ms. The 1.5 s belongs to the ask sent while the app returns.

*Verdict, with its scope.* On one emulator: the relay now tells the page its connection is gone when it goes, so the
page's state is true and no ask is sent into a dead connection; it does not shorten the return. ~~The return costs a
dial and a first frame on a fresh connection, about 1.5 s here, with either relay. What would shorten it is a
connection ready before the ask.~~ *Corrected 2026-12-26:* a dial and a first frame on a fresh connection cost 151 to
252 ms here once the app is in front; a connection dialled ahead gained nothing (§The return's dial).
Read beside it (*theory*, no case here shows it): the relay ends the page's session when the server itself closes too,
dropping frames already queued for the page; the page re-asks what it is owed on the new session, a re-ask at worst.
The relay closes the page's socket without a Close frame (the page sees 1006), and the downloader re-dials on any
closure. Each `app.jsonl` row's `round` reads 1; the round is the file's order and the relay log's clock.

## The return's dial (pre-registered 2026-12-26, before its counted run)

*The decision.* How a connection is ready before the reader's first ask after a return. Options, simplest first:
(1) the page dials at the return: `consumer.js` already forwards `visible` to the downloader as `check`; a session closed
by then is re-dialled idle (`lost(false, { idle: true })`), no relay line; (2) the relay dials at the loss and hands the
new connection to the page's next session; (3) the connection kept alive in the background.

*Why the backgrounded app's pings went unanswered (sources, read 2026-12-26).* AOSP at tag `android-16.0.0_r1`, the
image's release (API 36), `services/core/java/com/android/server/net/NetworkPolicyManagerService.java`, at the service's
start, unconditionally:

> `enableFirewallChainUL(FIREWALL_CHAIN_BACKGROUND, true);`

and the delay before a uid loses the network:

> "Delay after which a uid going into a process state greater than or equal to
> {@link NetworkPolicyManager#BACKGROUND_THRESHOLD_STATE} will lose network access. [...] Note that there is no delay
> while granting network access." (`mBackgroundRestrictionDelayMs = TimeUnit.SECONDS.toMillis(5)`; with the flag
> `useDifferentDelaysForBackgroundChain`, 20 s for `PROCESS_STATE_TOP_SLEEPING` and `PROCESS_STATE_LAST_ACTIVITY`,
> 2 s below them)

`core/java/android/net/NetworkPolicyManager.java`, same tag:

> `public static final int BACKGROUND_THRESHOLD_STATE = ActivityManager.PROCESS_STATE_TOP_SLEEPING;`
> [...] `return uidState.procState < BACKGROUND_THRESHOLD_STATE || (uidState.capability & PROCESS_CAPABILITY_POWER_RESTRICTED_NETWORK) != 0;`

*Theory, from those lines.* An app sent home falls to `LAST_ACTIVITY` or below, past the threshold, and its uid is
blocked from every network 5 to 20 s later unless it holds the power-restricted network capability (a foreground
service, or a power-save allowlist). The relay runs in the app's uid, so its pings and anything it dials in the
background are dropped: (2) and (3) are ruled out without a foreground service, which this page does not weigh as the
smallest app. At the return the block lifts with no delay, so (1) is the form. This run reads `dumpsys netpolicy` for the
app's uid in front and 30 s after home to confirm the block on the emulator.

*Predictions.* (D0) The netpolicy line for the uid at home names a background block (`APP_BACKGROUND`), not in front.
(D1) With the dial at the return (*fix*), the relay's log has the new session opened **before** the return's
`request_frame` when the reader asks 2 s after the return; asked at the return itself (gap 0), the ask waits on that
dial (`live` awaits `resuming`) and no ask goes out on the old session. (D2) At gap 2 s, the fix's ask paints faster than
its round's parent's (the dial and the first frame no longer in front of it); at gap 0, no faster. *Refuted* if, in any
fix round at gap 2, the new session opens after the ask (the page did not see the closed session at `visible`: the
shell's `onResume` is the next form), or the fix's time at gap 2 is not below its round's parent's.

*Protocol.* The workflow's `[return]` run: the `return` visit only (60 s at home, slice 28 asked), the page with the
dial (*fix*) and without it (*parent*: `2f5a990f4`'s page, made by `sed` taking out the one line; the same edit is the
mutant), each asked at the return (gap 0) and 2 s after it (gap 2), the four in an order seeded per round
(`20261228 + round`), three rounds, one APK built per visit, the relay of `2f5a990f4` in all. The 2 s is an assumption
for a reader's first touch after a return, not measured. The client's own test (`aReturnRedialsAClosedSession` in
`client/transport/downloader.test.mjs`) and its mutant (the line taken out: it fails) ran in this container.

### Results (measured, run 51924264368 at `5633d9d82`, 2026-12-26)

Fixtures as §The return's fix: `dbts_a1`, one API 36 x86_64 emulator (`BE2A.250530.026.F3`), WebView 133.0.6943.137,
one `ubuntu-24.04` runner, the relay of `2f5a990f4`; three rounds of four visits in the seeded order, 12 of 12 painted
exact. Raw rows: `lab/page-whole/rows/return-dial-51924264368/` (the relay's host checks 10 of 10 in the same run).
Behaviour and an order on that runner; no time is a phone's.

| arm, gap | round 1 | round 2 | round 3 | the relay's log after the loss |
| --- | --- | --- | --- | --- |
| fix, 2 s | 304 ms | 303 ms | 252 ms | a session opened at the return, the ask on it 1.26 to 1.54 s later (3 of 3) |
| parent, 2 s | 151 ms | 251 ms | 252 ms | a session opened at the ask, the ask on it 3 to 6 ms later (3 of 3) |
| fix, 0 s | 1806 ms | 1456 ms | 2061 ms | **two** sessions opened, slice 28 asked and sent on both (3 of 3) |
| parent, 0 s | 2037 ms | 1375 ms | 1558 ms | one session, opened with the ask (3 of 3) |

**D0 holds.** In front: `procState=TOP`, `effective=NONE`; 30 s after home: `procState=LAST`, `cap=-------T`,
`blocked_state={blocked=APP_BACKGROUND,allowed=NONE,effective=APP_BACKGROUND}` (12 of 12). The backgrounded app's
network is cut by the system, as the sources say: (2) and (3) stay ruled out without a foreground service.

**D1 holds at 2 s; at 0 s the fix sends a frame twice.** The page saw the closed session at `visible` and dialled before
the ask in 3 of 3. Asked at the return itself, the ask's own dial (`live`, which awaits only a resume already running)
and the return's resume both dialled, and each sent slice 28 (*derived* from the log's order: the ask reached the
worker before `check`).

**D2 is refuted.** At 2 s the fix is not below its round's parent (above in rounds 1 and 2, equal in 3): a fresh dial and
its first frame cost the parent 151 to 252 ms, so there was nothing for a dial ahead to take away. At 0 s neither arm is
faster; the 1.4 to 2.1 s is the ask sent while the app comes back (the renderer's resume and the uid's firewall lifted on
its process state's change; *not split here* by process, but the relay's log puts part of it on its QUIC leg: the ask
to the server's frame took 365–996 ms at 0 s against 78–245 ms at 2 s, all on fresh connections, *derived*). At 2 s the
session dialled ahead was slower to its first frame on that leg (211–245 ms) than the parent's fresh one (78–215 ms),
3 of 3, unexplained in three rounds; "gains nothing" holds.

*Verdict, with its scope.* On one emulator: the page's dial at the return is withdrawn (the line and its test taken out
in the commit after this run): it gains nothing at 2 s and sends a frame twice at 0 s. Nothing in the transport waits in
front of a return: once the app is in front, the reader's first picture after 60 s at home costs a new connection's
151 to 252 ms here. Whether a phone's touch can land before the app is in front, and a phone's own dial time, are a
phone's measurement.

## The iOS shell's scheme link behind the keyed relay (measured, 2026-12-26)

The relay answers 403 to an upgrade without its key, and its CLI makes a fresh key each start. The iOS shell's
`Carrier` dials the relay with the page's own query, so `lab/viewer-shell/serve.sh` now writes the scheme link as
`viewer://app/carrier?key=…`, the printed `ws_url`'s query; `app-session`'s opening ask appends `&ask=` to it
(`openingAskUrl`). Nothing in the page or the relay changed. Checked by `page-whole-android.yml`'s iOS job, a commit
with `[ios]`: `LINK=scheme ROUNDS=1 lab/viewer-shell/ios/run.sh` on the iOS 18.6 and 26.2 simulators, then its mutant
(the scheme link without the key) on 26.2. Fixtures: `dbts_a1` (56 frames, HTJ2K); one `macos-15` runner, Xcode 16.4.
Behaviour only; no time here is a phone's.

| run, commit | what the visits showed | why |
| --- | --- | --- |
| 51914104130, `d77f849d8` | the shell did not build | `ios/run.sh` compiled `Shell.swift` without `Channels.swift`, which it names; fixed as `lean.sh` builds it |
| 51915220881, `aaa2e37f0` | nothing drawn, key or not; the relay's log empty | without WebTransport (both runtimes) `viewer/head.js` takes `ws` over the transport file's `app`, and `new WebSocket` refuses `viewer://` before any dial; `run.sh` now names `client=app` in its pages, as `lean.sh` does |
| 51919220334, `b8a3152c9` | nothing drawn: "Importing a module script failed" | the job's `build.sh --product` writes no `app-session.js`; the job builds all |
| 51925820851, `da39348bd` | every session opened with the key and its ask (2 258 of them); nothing drawn. The mutant: 403 eighteen times, nothing drawn | the first QUIC dial went unanswered in 1 s on that runner; the relay remembered TCP for the network, and the lab's server served no WebSocket (connection refused); `serve.sh` now starts it with `--websocket` for every link |
| **51932889018, `301cc59e1`** | **56 of 56 exact, first and second visit, both runtimes; the return's ask painted, both; the second visit read 56 from the cache on 26.2 and none on 18.6** (no `createWritable` there, as in the 12-23 run of this shell before the key); the relay's log: six sessions opened (one, 26.2's second visit, with no opening ask, its frames from the cache), QUIC throughout, no `no QUIC answer`. **The mutant: 403 eighteen times, the page's start failed (the scheme answered 502), nothing drawn** | B1 closed |

Rows: [`page-whole-android/ios-51932889018/`](page-whole-android/ios-51932889018/), and the four before it beside it.
A finding outside this page: a page served from the iOS shell without WebTransport ignores the transport file's
`app` (the lab names it in the link); its fix is the page's, not the lab's, and is queued. Once, on one runner, the
relay's first QUIC dial took over 1 s on loopback and the relay kept TCP for the rest of its life; the next run
answered in time. Whether 1 s is short on a phone's cellular network is the phone's to show, not this runner's.

## One endpoint for the relay (pre-registered 2026-12-26, before its runs)

*The question.* This relay dialled from `quinn::Endpoint::client`; `carrier-ask-wait`
([`../../native/evidence/carrier-ask-wait.md`](../../native/evidence/carrier-ask-wait.md) §The change) gave the relay's
old `main` `native_client::transport::endpoint`, the client's one way to make an endpoint. Gathered together, the relay
must keep one. Simplest first: `native_client`'s, since it removes a second way to dial; `Endpoint::client` only if a
check below fails on it.

*What each sets that the other does not (read at the gathered tree, quinn 0.11.11 as `patched/quinn`).* Both build
the endpoint with `EndpointConfig::default()` and no server side; the transport settings (Chromium's receive windows,
the 15 s ping, quinn's default 30 s idle) are the relay's `client_config`, per connection, the same under either. Two
things differ, both the socket's:

| | `Endpoint::client("0.0.0.0:0")` | `native_client::transport::endpoint(server)` | what it should change here (*theory*) |
| --- | --- | --- | --- |
| receive buffer | the kernel's default | 1 MiB asked, capped at `rmem_max` | on the emulator, 229 376 to 262 144 bytes (`carrier-ask-wait.md`, *measured*), 14 % more: no behaviour; the simulators bind on the Mac's kernel, its limits not read here |
| address family | IPv4 wildcard only | the server's: an IPv6 server is reachable | none: every run here dials `127.0.0.1` |

Also changed with the join: the endpoint is rebound only when the network named is a new one (`only_a_new_network_rebinds_the_endpoint`,
mutant caught), not at every path update (the iOS trial review's m4); the relay's `--key` lets a kit name the key ahead,
since `link-total-cost`'s kit builds the page's transport file before the relay starts on the device and the keyed
relay refuses a bare `ws_url` (not run here: no kit is built by this row).

*Expected, pushed before the runs (behaviour only, a run each).* With `native_client`'s endpoint, workflow
`app-relay-one-endpoint` (this page's jobs and `page-whole-iphone.yml`'s, as written):

* E1: every frame exact, the first visit and the return, on the emulator and on the iOS 18.6 and 26.2 (scheme link) and
  26.2 (page kept whole) simulators. *Refuted* by any frame missing or wrong.
* E2: on the iOS page kept whole, the lost session read in the relay's log before the return's ask
  ([`page-whole-iphone.md`](page-whole-iphone.md) §The return's fix, F1). *Refuted* if the ask goes first.
* E3: with UDP dropped, the same frames over the server's WebSocket after the 1 s deadline, and the second dial
  remembering it (`relay_checks.sh`, here and on the runner; its mutants redone). *Refuted* if any check is false.
* E4: `carrier-ask-wait`'s own check holds (`the_client_socket_holds_what_chromium_s_does`, its mutant caught), and
  the relay's mutants (the key left out, iOS's key left out) still fail.

If E1 to E4 hold, the joined relay keeps `native_client`'s endpoint; if any fails, `Endpoint::client` is tried on the
same checks, and if both fail both failures are named here and the trials stay apart.

### Results (measured, run 51964006947 at `21e2436b6`, 2026-12-26; behaviour only)

Fixtures: `dbts_a1` (56 frames); the API 36 x86_64 emulator, WebView 133.0.6943.137, on `ubuntu-24.04`; one `macos-15`
runner for each iOS job (Xcode 16.4), the iOS 18.6 and 26.2 simulators; this container for the relay's host checks
(Linux, root, loopback, `rmem_default` 212 992, `rmem_max` 4 194 304). Rows:
[`page-whole-android/relay-one-endpoint/`](page-whole-android/relay-one-endpoint/).

| check | got |
| --- | --- |
| E1, Android: 21 visits, three rounds | every frame exact: fill 56 of 56, first, on demand, the change's slices, the return's 8, 3 of 3 each; mutants as before (the cookie: 403, nothing drawn; noticing: the slices painted on the one session) |
| E1 and E2, the iPhone page kept whole (26.2): 18 visits | every frame exact, 3 of 3; the lost session (`connection lost: timed out`) read 0.26 to 0.59 s before the app's `active`, the return's ask on a new session, 3 of 3; the key's mutant: 403, nothing drawn |
| E1, the iOS scheme link, 18.6 | first and second visit 56 of 56 exact; the return's 8 painted |
| E1, the iOS scheme link, 26.2 | **first visit: 52 of 56 received, all exact, frame 55 never arrived before the check ended**; second visit 56 from the cache; the return painted. The mutant: 403 eighteen times, nothing drawn |
| E3: `relay_checks.sh`, here and on the runner | 9 of 9 both; its five mutants here (the key not checked, the deadline at 30 s, the network not remembered, no ping, the loss not read) each fail their own checks and no other |
| E3: `serve_checks.sh`, here | 8 frames over TCP with the server's UDP dropped |
| E4: `the_client_socket_holds_what_chromium_s_does` | passes; with a buffer of 0 asked it fails |

*E1 refuted on one visit.* On 26.2's first visit the relay's QUIC sessions to the server brought frames about 1 s
apart (session 6: frames 0 to 8, median gap 1.0 s), the page ended and re-dialled four sessions, the fifth missed the
1 s deadline and went over the server's WebSocket, and the check ended with 52. The 18.6 visits on the same runner
filled at a median gap of 0.098 s. That simulator took 245 s to boot (the visit's start to its `load`); the server
and relay were alive throughout (`served.log`). The run before at the parent's relay (`viewer-without-socket.md`,
run 51957011027) missed QUIC at once on that visit and filled over the WebSocket. Whether this miss is the endpoint's
or the loaded runner's is not shown by one run on one machine (*theory*: the socket's buffer can only hold more).

*Decided next, pre-registered here before its run:* the `ab` job, a commit with `[ab]`: the scheme link's visits on
iOS 26.2, `LINK=scheme ROUNDS=1`, the relay on `native_client`'s endpoint against the same relay on `Endpoint::client`
(the only change, made by `sed` in the job), two rounds an arm in a seeded order (20261226 + round: native, client;
client, native), one `macos-15` runner; the runner's `net.inet.udp.recvspace` and `kern.ipc.maxsockbuf` read. *If*
`native` misses a frame where `client` does not, in both rounds, the join keeps `Endpoint::client`; *if* both arms
fill alike (exact or both short), the miss is the runner's and the join keeps `native_client`'s; anything between is
named as not decided.

### The A/B (measured, run 51968441799 at `087853a50`, 2026-12-26; behaviour only)

One `macos-15` runner, Xcode 16.4, the iOS 26.2 simulator, `dbts_a1`; `net.inet.udp.recvspace` 786 896,
`kern.ipc.maxsockbuf` 6 291 456, so `native_client`'s 1 MiB is granted there (*derived*). Rows:
[`ab-51968441799-087853a50/`](page-whole-android/relay-one-endpoint/ab-51968441799-087853a50/).

| round, arm (in the order run) | first visit | second visit | return | QUIC missed at 1 s |
| --- | --- | --- | --- | --- |
| 1 native | 56 of 56 exact | 56 exact | painted | no |
| 1 client | 56 of 56 exact | 56 exact | painted | once (the second visit), then the WebSocket |
| 2 client | 56 of 56 exact | 56 exact | painted | no |
| 2 native | 56 of 56 exact | 56 exact | painted | once (the second visit), then the WebSocket |

**Both arms fill alike, so by the rule above the miss of run 51964006947 is the runner's, not the endpoint's, and the
joined relay keeps `native_client`'s endpoint.** Each arm met one QUIC handshake over 1 s on loopback, the same
miss the relay then remembers for the network's life (queued apart as its own row). *Scope:* four visits on one
runner, a simulator's behaviour; no time here is a phone's, and nothing here says the larger buffer helps.

## The miss forgotten when QUIC answers again (measured, this container, 2026-12-26)

*Found* on the iOS simulator host (run 51949416540, rows on `claude/ios-shell-server-lost`): one session's handshake took
over 1 s on a loaded runner, the relay remembered network 0 as dropping UDP, and every later session, 4 852 of them, went
over TCP; nothing cleared the memory while the network stayed the same. *Decides:* the relay's memory of a QUIC miss.

| Option, simplest first | What it removes | What it costs (*theory*) |
|---|---|---|
| (a) the browser's rule: the miss remembered; a session over TCP on a remembered network (the one that missed included) dials QUIC once beside it, and an answer within the deadline forgets the miss | the stranding: one slow handshake no longer holds every later session on TCP; one rule for both clients | one QUIC dial in the background per session over TCP: on a network that drops UDP a few Initial packets unanswered for 1 s, no wait for the reader |
| (b) nothing remembered | the memory and its set | every session on a network that drops UDP waits the 1 s deadline; §The decision's "the next session does not wait" given up |
| (c) a timed memory | nothing of (a)'s; adds a clock | a reader stranded on TCP until the time runs out, and on a dropping network a 1 s wait once per period |

**Built: (a).** `probe` in `lab/loopback-relay/src/lib.rs`: the same `dial` and `QUIC_DEADLINE` a session uses; nothing
in `native_client` moved. *Corrected 2026-12-26:* as first built, the session whose own dial missed dialled nothing beside
it, so a slow handshake cost two sessions on TCP where the browser's (`dialEither` probes after its own fallback) costs one;
the dial beside is now spawned where both paths meet, after the miss as after the memory. It differs from the browser's
in two ways, both from where the memory lives: the relay's is
the app process's, so it keeps no day (`downloader.js` stores its host in IndexedDB across visits, hence `DAY_MS`), and
it is per network rather than per host (the relay has one server). The browser probes once per page; the relay once per
session it sends over TCP.

*Checked* (`relay_checks.sh`): the dropped run is now three sessions, the third 2 s after the second so that the second's
dial beside it has gone unanswered, then the rule removed and two more sessions: the fourth still over TCP, the fifth
over QUIC (`udp-passed-back-to-quic`: four sessions over the server's WebSocket, not five). `udp-dropped-asked-once`
kept as it was: one deadline waited in the three dropped sessions. On the parent (`7268ee38d`) `udp-passed-back-to-quic`
is false and the other eleven true; built, 12 of 12. Four mutants, each caught: the miss
forgotten as the dial starts (`udp-dropped-3`, `udp-dropped-asked-once`), no dial beside, the answer not forgetting
(both `udp-passed-back-to-quic`), the miss not remembered (the three after the first). Rows:
[`page-whole-android/relay-miss-remembered/here/`](page-whole-android/relay-miss-remembered/here/). *Scope:* loopback in
this container, the series of `gen_live_cell_fixture.sh` (64 frames of 256 KiB), the UDP dropped by one `iptables` rule;
not rerun on the runners or in the apps.

*Checked, the fix* (2026-12-26, rows [`page-whole-android/relay-miss-remembered/fix/`](page-whole-android/relay-miss-remembered/fix/),
`run.sh` there): `slow-handshake-next-over-quic`, a new relay whose server is paused (`SIGSTOP`) before the first session
and resumed when the relay logs the miss: the dial's packets wait unread past the deadline, so the session misses and goes
over TCP; the dial beside it, queued rather than dropped, is answered once the server runs; the next session goes over
QUIC (one session over the server's WebSocket, not two). It waits on the "answered beside it" line, up to 5 s, so its
pass does not ride on a timing; and it does not use the drop rule, so quinn's Initial retransmit near the 1 s deadline
(the review's m1) plays no part. `udp-passed-back-to-quic` now asks that the fifth session add no TCP session, not that
four went before it: if the third's dial beside it lands after the rule went, the fourth comes back too, and the check
holds (m1 answered). On the fix 13 of 13; on its parent (`b8d46921c`) `slow-handshake-next-over-quic` false, the other
twelve true. The four mutants above, each caught again (`fix/summary.txt`): no dial beside and the answer not forgetting
by `udp-passed-back-to-quic` and `slow-handshake-next-over-quic`; the miss forgotten as the dial starts and the miss not
remembered by `udp-dropped-2`, `udp-dropped-3` and `udp-dropped-asked-once` (the first now forgets beside session 1). *Scope:* as above; a paused server stands in for a loaded host's
slow handshake, one run per arm, no time quoted. A reader moved to TCP for no reason (a slow handshake) comes back on the
next session once the dial beside the one that missed is answered.

## Verdict, with its scope

**The list holds; the Kotlin count holds; the shared Rust is 1.29 × its estimate, past the 1.25 × this page set.**
Built as lab code, steps 2 to 5 of `page-kept-whole.md` §6 do what that page lists on one emulator and one runner:
every frame exact in a fill and on demand, both doors closed to another user, UDP dropped carried over TCP after 1 s
and remembered until a QUIC dial beside a TCP session (the one that missed included) is answered, a lost Wi-Fi re-dialled on mobile data and back, a return from 60 s in the background painted. The page
changed in no line. The step that grew is the relay's start/stop entry (about 10 lines estimated, 94 built: the runtime,
the state the network's change needs, the accept loop and the address parsing it took over from the old `main`); the
JNI is 54 against about 20. Neither is the link, and the page must change nothing. Two defects were found and acted on:
the quiet session's 30 s idle death (fixed here, the ping, with its mutant) and the return's re-dial at the first ask
(§The return's fix); the return's dial ahead was tried and withdrawn (§The return's dial). *Scope:* the emulator's two networks share one NAT to the runner, so a change there
is not a phone's change of address; no time here is a phone's; isolation did not take on this WebView; step 1 (the
series named on a raw connection) and the CA path against a real certificate are not built or run.

## Fixtures and limits

The series `dbts_a1` (56 HTJ2K frames) from `scripts/demo-series.sh`; one API 36 x86_64 Google APIs emulator, its
WebView 133.0.6943.137, on GitHub's `ubuntu-24.04`; the relay's host checks in this container and on that runner, with
`gen_live_cell_fixture.sh`'s 64 frames of 256 KiB, loopback. Three rounds; times only between arms interleaved on that
runner. The doors were tried by uid 2000 (`adb shell`), not by a second app. Counts at `9eac7216b`.

## In plain words, for the owner

We built the small app that keeps our viewer page as it is and makes only the network part native, as a lab trial on
the Android emulator. It works as the plan said: every picture arrives exact, a network that blocks the fast
connection falls back to an ordinary one after one second (and remembers that network), losing Wi-Fi with mobile data
up keeps the viewer going, and coming back from the background works. Other users on the phone cannot read from the
two small servers inside the app: each start makes a fresh secret that only the app's own page holds. Not one line of
the page changed.

It is a little bigger than counted: about 370 lines of shared Rust instead of 285, and about 140 of Kotlin instead of
120. The extra Rust is the part that starts, stops and watches the network, not the connection itself.

Two things were wrong and are dealt with. A connection left quiet for 30 seconds died; it now sends a small ping every
15 seconds. And after the app sat in the background, the first picture asked for waited about 1.5 to 2 seconds for a
new connection. A first fix made the inside of the app notice the lost connection at once, so nothing is asked into a
dead line. A second try dialled the connection the moment the app came back; it made nothing faster and is withdrawn.
The wait we saw was not the connection: asked two seconds after coming back, a fresh connection gives the picture in
about a quarter of a second; asked at the very instant the app returns, any version waits 1.5 to 2 seconds for the app
itself to wake. Android also cuts an app's network about 5 to 20 seconds after it leaves the screen, so nothing can be
kept ready in the background without a permanent notification (a foreground service), which we do not propose. Nothing ran on a real phone: the S23 is next.

Joined with the other app studies (2026-12-26), the small Rust part now opens its connections the one way the rest of
our native code does, with the same larger receive buffer the browser asks for. Every check of both trials was run
again on it, on Android and on two iPhone simulators: every picture exact. One iPhone visit fell short once on a
loaded test machine; run again beside the old way on one machine, both ways behaved alike, so that was the machine.

When one connection attempt was slow on a busy test machine, the relay decided the network blocks the fast way and sent
every later visit the slower way for good. Now each visit sent the slower way, the one whose attempt was slow included,
also tries the fast way once, quietly, and if it answers, the next visit uses it again. On a network that really blocks it, nothing changes for the reader. This is
the rule the browser viewer already keeps.
