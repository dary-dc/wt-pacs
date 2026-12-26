# What do both orders of the native client's switch share, and does it switch as the harness's reconnect does once built in `client/native`?

*2026-12-24. Follows `switch-cases.md` (on `claude/switch-cases`, `6bf157237`) §4, which counts seven parts every
version needs, and [`first-version-trial.md`](first-version-trial.md), whose cells and server this check reruns.
Emulation only: behaviour, and differences between arms interleaved on one runner, never a phone's times. Sections 1–2
are **pushed before the first counted run**.*

## 1. The decision

None between moving and reconnecting: the seven shared parts are built in `client/native` so that either order costs
less later. The check decides whether they stand as the product's code.

| outcome | leads to |
| --- | --- |
| the native arm matches the harness's reconnect in every cell, every frame exact, none missed | the seven parts stand in `client/native`; each order's step on top is what §4 counts |
| a cell differs beyond 0.1 s a wait, a frame is missed or not the bundle's | a defect in the parts or a difference §2 does not hold; read from the rows, fixed before either order builds on them |

## 2. What was built, what theory predicts, the protocol

The seven are the plain reconnect (*SC* §4: "plain reconnect parts 7"). Where each is, and where it was proven:

| part | in `client/native` | from `lab/switch-client` |
| --- | --- | --- |
| the system's signal | `netlink.rs` (rtnetlink, Linux and Android) | moved whole |
| the socket bound to its network | `path.rs` (`android_setsocknetwork`; a failed send reported) | moved whole |
| the dial off the event loop, with its retries | `transport.rs` `Dialer` (one configuration, a session on a given endpoint); `redial.rs` spawns each dial; the re-dials as the browser's (§6, *corrected 2026-12-24 and 2026-12-26*) | the spawned dial from make-before-break; the tries are the browser's (`docs/ARCHITECTURE.md` §Re-dial and re-issue), new here |
| asks re-asked on a new connection | `redial.rs` `re_asks` | the plain reconnect's |
| the silence rule, a dial with the old dropped | `redial.rs`, 3 s by default, counted only while a session is up | the stall trigger's |
| the return check | `redial.rs` `returned`, `stale`, `boot_clock` (`CLOCK_BOOTTIME`) | new here: no lab code had it |
| the old connection closed from the new socket | `redial.rs` `dial`: closed, the one endpoint rebound, then the dial | the plain reconnect's |

`lab/switch-client --mode native` drives `native_client::redial` with the harness's reader and rows; each frame is compared
byte for byte with the series bundle (`exact=` on its row). The harness's own `--mode plain-reconnect` is the
**reconnect** arm.

*Theory.* The two arms differ in four things, none of which reaches a wait at these fixtures: the native client's receive
windows (6 MB a stream, 15 MB a connection) against quinn's defaults, with at most two 593 kB frames in flight; the dial
off the loop, where the plain reconnect re-asks at the handshake either way; the silence rule at 3 s, longer than any
cell's switch; and a failed send dials again on the default route, which in a Wi-Fi-lost cell has none until the
OS's word. **Predicted**: per cell, `native − reconnect` within ±0.1 s in every paired round; no miss; every frame exact.
**Refuted by**: a difference beyond 0.1 s in more than 2 of a cell's 12 rounds, any miss in the native arm, any frame not
exact.

*Protocol.* `first_version.py OUT --seed 20261224 --rounds 12 --arms reconnect,native`, every cell of
[`first-version-trial.md`](first-version-trial.md) §1 as written there (R = 80 ms, 20 Mbit/s, 593 kB frames, the server
with the BBR fix of its §6), the two arms in a seeded order per round; read by `shared_parts_rows.py OUT`
(late frames' summed lateness, or the jump's wait in the jump cells, paired by round). One GitHub runner, the workflow
`native-shared-switch-parts.yml` on this branch.

*SC*: `switch-cases.md` at `claude/switch-cases`, `6bf157237`.

## 3. What each order adds on top, in lines (*derived*, counted 2026-12-24)

Code lines, neither blank nor comment, tests apart. The seven shared parts: `redial.rs` 281, `path.rs` 129, `netlink.rs` 64,
and `transport.rs`'s `Dialer` and read hook, 74 added and 29 removed: about **520**, of which the lab no longer keeps its own
copies of `path.rs` and `netlink.rs` (193).

* **Reconnect first** (make-before-break, *SC* §4's four parts): the lab's beside-dial, the old connection that finishes
  what it owes and the first copy kept (`run.rs`'s `Old`, `Dialing`, `Dialled`, `make_before_break`, `on_dialled`,
  `retire_old`, `close_old_once_paid`; `rows.rs`'s `Frames`) are **99** lines, plus about 12 of fields and branches. That
  is a floor: the lab has none of rule 1's take-back or abandon, the mobile callback that alone hears `maxMsToLive`, or
  rule 2's re-ask at that deadline, none of which any code here counts.
* **Move first** (*SC* §4's two parts): the rebind on the signal is the lab's migrate branch, **4** lines over the rebind
  the shared parts already make (`redial.rs`'s `dial` without its close and its new connection); the reachability check
  of *SC* §0 is built nowhere, so not counted.

So once the shared parts exist, the move's step is the smaller by what the lab shows (about 4 against about 110 lines),
and each order's uncounted part (the reachability check; take-back, the callback and the deadline) is the larger unknown.

## 4. Results (*measured*, emulated, 2026-12-24)

Run 51476455108 at `515e78ed0`, the page at `7e5463048`; one GitHub `ubuntu-24.04` runner, 4 vCPU (Xeon 6975P-C),
kernel 7.0.0, iproute2 6.1.0; 7 cells × 12 rounds × 2 arms = 168 runs, seed 20261224. Raw rows:
[`rows/2026-12-24-shared-parts/`](../../../lab/switch-client/rows/2026-12-24-shared-parts/) (`summary.txt`, `runs.tsv`, one
directory a run). Fixtures: [`first-version-trial.md`](first-version-trial.md) §1's, 48 synthetic frames of 593 kB, one
switch a run.

* **No miss** in 168 runs; every native run ended `done` with 2 connections and one change, each by the OS's word (84 of
  84): no silence, no failed dial, no try spent.
* **Every frame exact**: 888 frames whole in the native arm, 888 byte for byte the bundle's.
* **The waits match**, `native − reconnect` paired by round (s):

| cell | measure | range | beyond 0.1 s |
| --- | --- | --- | --- |
| W-read, B-read, W-early | late frames' summed lateness | 0 in all 36 rounds | 0 |
| W-read-edge | the same | 0 to +0.002 | 0 of 12 |
| B-dead | the same | −0.004 to +0.005 | 0 of 12 |
| W-jump | the jump's wait | −0.007 to +0.007 | 0 of 12 |
| B-jump | the same | −0.007 to +0.007 | 0 of 12 |

* The new connection ready after the switch: 0.285–0.286 s in the Wi-Fi-lost cells, 0.083 s on Wi-Fi back, 1.083–1.085 s
  with the new path dead 0.5 s, the same to the millisecond in both arms.

The host did not saturate: no core was busier than 20 % in any second (`cpu.tsv`, 1 516 seconds); nothing past these
fixtures is claimed.

Each new test was broken on purpose and failed (11 mutations): the read hook's reports; the old connection's close, the
rebind, the re-asks at the new connection, the owed asks forgotten there; the idle line; the sixth try; a fill's run; the
silence's dial, the silence counted while dialling; the bundle comparison.

## 5. Verdict

**The seven shared parts stand in `client/native`**: driven through the trial's emulated switches they behave as the
harness's reconnect to within 7 ms a wait in every cell, with every frame exact and none missed. Scope: emulation on one
runner, Linux's rtnetlink as the system's signal, the plain reconnect only; the silence rule, the tries and the return
check were not exercised by any cell (their tests are loopback tests), and nothing here is a phone's time.

## 6. The tries, corrected (2026-12-24)

The blind review of this change found the tries were not the browser's though §2 said they were: an accepted session that
closed or stayed silent spent no try, so a server that accepts and never sends was re-dialled for ever (*shown* on
loopback: 13 sessions accepted, 12 silence re-dials, no ask failed in 15 s); the wait was a second from the failure, not
from the dial's start; the deadline doubled on every failure and was reset only by a frame (*derived*: 160 s by the
sixth); and a failed bind left nothing to dial again. Now, in `redial.rs` `dial`, every dial made while an ask is owed
spends one try, whatever ends it (a refusal, a close, a silence, a failed bind); a frame restarts the count; once six
are spent the next dial fails the owed asks by name instead. The tries start 1 s apart, start to start, a failed bind's on the default network's route (none: at the next network event); the deadline
doubles only when it ends a dial, at most 120 s, and is 5 s again once a session opens (`docs/ARCHITECTURE.md` §Re-dial
and re-issue). A network change no longer restarts the count, which is the browser's "since a frame last arrived".
Held by five loopback tests in `redial.rs`, 17 of 17 mutants of `redial.rs` and `transport.rs` killed. The trial's cells
are not rerun: in all 84 native runs every dial succeeded on the OS's word with nothing failed, a path this change leaves
as it was (one try spent, the 5 s deadline, no retry), and §4 holds.

*Corrected 2026-12-26:* the six tries are gone. Once they were spent, `dial` failed every owed frame, which at a silent
Wi-Fi with mobile data up is the page's defect ([`reconnect-after-a-loss.md`](reconnect-after-a-loss.md) §9;
`docs/client/evidence/a-frame-lost-in-an-outage.md` §Owed past the re-dials). Now what is owed is dialled for until it
arrives or is refused; `redial` starts a re-dial on the default network no sooner than 1 s after the last began, until a
frame arrives, and the system's word (`moved`) dials at once. *By reading:* `retry_at` spaced only a failed dial or bind;
a session closing before a frame (`closed`), a failed write and a failed send re-dialled at once, bounded until then only
by the count, so the spacing is needed, as the page found. *Shown by test only, no emulator run:* twelve refused dials
fail no ask and the dial that opens answers an ask and a fill's run; eight silent accepted sessions re-dialled at least
1 s apart, the ask answered on the ninth; the spacing waived by a frame and by the system's word. Three mutants killed
(the failure path restored, the spacing removed, its reset at a frame removed). On a network that is truly dead the
reader's frames stay pending and a re-dial starts each second, each within its deadline; nothing in `redial.rs` ends that
wait, the caller's own limit does (the switch client's 120 s).

## 7. The lab suite's slow-link test (*measured*, 2026-12-24)

The review saw `a_frame_slower_than_the_silence_is_no_change` fail 7 of 12 at this change and 0 of 7 before it. The
cause is the test's relay, not the change: the moved `path.rs` is byte for byte the lab's (git: a 100 % rename), `fire` a
pure move, and the lab lock adds only `libc` and `native-client`. The `Then::Slow` relay slept 1 ms after each datagram
to the client without reading, so its socket from the server overflowed (the kernel's `RcvbufErrors` rose by 438–492 a
run, of about 1 800 datagrams); quinn's loss recovery then left read gaps up to 267 ms, against a 300 ms silence. The
relay now queues and sends one datagram a millisecond, still about 1 MB/s (*corrected 2026-12-24*: not "losing
none": its socket from the server still overflowed 85–95 times in every run of the test alone, as a task on the test's
one runtime thread, which also runs the client and the server, read it; §7.2). Whole `switch-client` suite,
interleaved, one cloud container (4 CPUs, `rmem_default` 212 992):

| arm | runs | the slow-link test failed | `the_reader_keeps_asking_on_the_old_connection_while_the_new_one_dials` failed |
| --- | --- | --- | --- |
| before the change, `2f8e2b6ad` | 18 | 10 | 5 |
| the change, `1847dba7b` | 18 | 4 | 3 |
| the change, the relay fixed | 18 | 0 | 4 |

*Corrected 2026-12-24*: the fixed relay's 0 of 18 does not hold in general; the next review saw the test fail 1 of 12
in the whole suite at `14cbe3380`, and §7.2 1 of 18. The review's 7 of 12 against 0 of 7 was chance; both arms fail it. With the read hook's silence restart removed the fixed
test still fails (2 of 2). The second test's failures are older than the change and unchanged by it. Neither is in
`scripts/gate.sh`, which runs other lab crates' tests and this crate's row checks only. Raw rows:
`docs/queue/NATIVE-SHARED-SWITCH-PARTS-FIX/lab-suite-runs.tsv` on `claude/work-ledger` at `a0d249fec`.

### 7.1 The make-before-break test (*measured*, 2026-12-24)

`the_reader_keeps_asking_on_the_old_connection_while_the_new_one_dials` failed with `run: handshake: timed out` after
30 s: the first connection's handshake, not the second's. The cause is its fixture. `serve` returns before the server
listens; the test's held relay forwards the first Initial, the kernel answers port unreachable, and the relay's task
toward the client read that refusal as an error and ended, so nothing reached the client again. The other relay skips
such an error; the direct tests' client retransmits. Shown: the server started 50 ms late fails the test 1 of 1 before
the fix and passes 3 of 3 after it. Fixed in the fixture at `223527ed5`: the relay's task skips a failed read. The client
is not changed. The test still fails with the make-before-break arm off, with the dial awaited in the run's loop, and with
the relay holding nothing. Whole suite, 18 rounds, before `14cbe3380` and after `223527ed5` in a seeded order (seed
20261224), each alone and then both at once, one cloud container (4 CPUs, debug build):

| arm | alone: this test failed | both at once: this test failed |
| --- | --- | --- |
| before | 3 of 18 | 6 of 18 |
| after | 0 of 18 | 0 of 18 |

With both suites at once, `a_native_silence_dials_once_with_the_old_dropped` failed 9 of 18 in each arm (two silence
changes, not one). It is older than this fix and has its own row. `a_frame_slower_than_the_silence_is_no_change` failed 2
of 18 alone after the fix and 1 of 18 at once before it. Raw rows: `docs/queue/SWITCH-CLIENT-REASK-FLAKE/reask-runs.tsv`
on `claude/work-ledger` at `280ea4fad`. `cargo test -p switch-client` is not in `scripts/gate.sh`. It should stay out until the
silence test holds under load, because a gate that fails on unrelated runs is ignored.

### 7.2 The slow-link relay's drops (*measured*, 2026-12-24)

Located with each UDP socket's drop count in `/proc/net/udp`, read every millisecond while the test ran: all of the
relay's drops are on its socket from the server, none on the socket toward the client, the client's or the server's.
Fixed in the fixture at `778ede970` and `6eabff2de`: a thread of its own reads that socket, and skips a refusal read
before the server listens (the first form ended on one and failed the whole suite 2 of 2 with `run: handshake`). The
client is not changed. Before `49d5e43e4` and after `6eabff2de` in a seeded order (seed 20261224), one cloud container
(4 CPUs, debug build, loopback, `rmem_default` 212 992):

| | before | after |
| --- | --- | --- |
| the test alone, 10 runs: its relay's drops a run | 85–95, every run | 0, every run |
| the test alone: failed | 0 of 10 | 0 of 10 |
| whole suite, 18 runs: the slow-link test failed | 0 of 18 | 1 of 18 |
| whole suite: the kernel's UDP `RcvbufErrors` a run | 148 159–225 220 | 41 288–87 000 |

The before arm is the relay mutated back: its drops came back in 10 of 10 runs. The one failure after is a change
counted where there is none, with no relay drop to cause it, under the whole suite's load; its cause is not located
(*corrected 2026-12-24*: located, §7.5: under load the relay's socket from the server still drops, 1–84 a suite in 18
of 129 loaded suites, and each of the 6 failures where they were read had some; the drops above were read with the test alone). The drops
left in the suite are the client's socket: one whole suite at `6eabff2de` dropped 60 567 datagrams, all on unconnected
sockets, and `none_leaves_the_connection_on_its_unbound_socket` alone 12 645 on the client's socket and 0 on the
server's. The tests reading a server directly send 40 MB at loopback speed from a server on the client's own runtime
thread; how a phone's client socket fares at its link's speed is not measured. Raw rows (and a first pass's 13 runs, the
slow-link test failed before 1 of 7, after 0 of 6; the rest lost): `docs/queue/SWITCH-CLIENT-SLOW-LINK-DROPS/` on `claude/work-ledger` at `2f70b573f`.

### 7.3 The native silence test under load (*measured*, 2026-12-24)

`a_native_silence_dials_once_with_the_old_dropped` (a fill of 40 frames of 256 KiB, the path dark for 1 s, a 300 ms
silence) counted two silences, not one, when two suites ran at once (§7.1). Its rows show where: the first silence and
its dial as meant, then a second 1.2–2.0 s after the new connection's handshake, mid-transfer, frames in flight, the
path long back. Not while dialling: the client arms its silence only with a session open. The cause is the fixture: the
dark relay is the slow-link relay (§7.2), whose socket from the server overflowed while the test's one runtime thread was
busy; quinn's loss recovery then left a read gap past 300 ms, which the rule rightly counts. `778ede970` and `6eabff2de`
fixed it; the test and the client are unchanged, so it checks what it checked. Before `49d5e43e4` and after `6eabff2de`,
both with `514a913b5`'s assertion messages, in a seeded order (seed 20261224), one cloud container (4 CPUs, debug build,
loopback):

| | before | after |
| --- | --- | --- |
| two suites of one arm at once, 18 rounds: the test's longest wait between media rows after the second handshake | 31–430 ms, median 213 | 9–46 ms, median 22 |
| the same: over the 300 ms silence, and the test failed | 4 of 36, the same 4 | 0 of 36 |
| two suites of one arm at once, 8 rounds: the test failed | 1 of 16 | 0 of 16 |
| whole suite, 18 rounds alone, and before with after at once: the test failed | 0 of 36 | 0 of 36 |
| the test alone beside four busy loops, 10 rounds: failed; the kernel's UDP `RcvbufErrors` a run | 0 of 10; 7 684–65 487 | 0 of 10; 668–1 020 |

Before with after at once failed 0 of 18 here against §7.1's 9 of 18: the load that starves the relay varies between
containers, and the longest wait is the steadier reading. Three mutants of the client's rule each fail the test 3 of 3
(the silence armed while dialling, a new session not restarting it, a silence that dials nothing). Over all 88 suites
after, `a_frame_slower_than_the_silence_is_no_change` failed 2 (§7.2's open cause, located in §7.5) and
`the_native_reconnect_is_answered_what_it_owed` none, so its message is not caught (superseded: it failed later
runs, §7.4); its assertions now print the run's rows. `cargo test -p switch-client` stays out of `scripts/gate.sh` while the slow-link test fails about 1 suite in 44
(*corrected 2026-12-24*: 0 of 114 loaded suites since `496d2799b`, §7.5; the port race of §7.4 is still open).
Raw rows: `docs/queue/SWITCH-CLIENT-LOADED-SILENCE/` on `claude/work-ledger` at `e46f405ec` (`twins-runs.tsv` rounds 9–10
ran on a full disk and are not counted).

### 7.4 The native reconnect test under load (*measured*, 2026-12-24)

`the_native_reconnect_is_answered_what_it_owed` (a pace of 200 frames of 64 KiB, one forced change, dialled straight to
the server, no relay) failed 5 of 72 suites run two at once in the review of §7.3: a `change silence` 1.3–2.8 s after the
new connection's handshake dialled a third connection. The cause is the fixture: the test ran under the lab's 300 ms
silence (`--silence-ms`), and on a loaded container the client's reads paused past it, so the rule rightly counted a
silence. Each failure below has no media row for 301–352 ms before its silence; the client is unchanged. `bf295642b`
gives the test the product's silence, `native_client::redial::SILENCE` (3 s). Before `b0aea33ac`, after `bf295642b`, in a
seeded order (seed 20261226), one cloud container (4 CPUs, debug build, loopback); the wait is between the reader's media
rows after the new connection's handshake, an upper bound on the read gap:

| suites of one arm at once, 18 rounds | before | after |
| --- | --- | --- |
| two: the test's longest wait; over 300 ms; the test failed | 28–285 ms, median 87; 0 of 36; 0 of 36 | 7–285 ms, median 92; 0 of 36; 0 of 36 |
| three: the same | 23–395 ms, median 201; 13 of 54; 12 of 54, all among the 13 | 19–383 ms, median 152; 7 of 54; 0 of 54 |

This container's two suites at once did not reach the review's load; three did. With the 3 s silence the test no longer
checks that a new session restarts the silence (that mutant now passes it); §7.3's test still does (3 of 3 failed). A
forced change that dials twice fails it 3 of 3. Also seen: `a_dark_path_changes_once_per_silence` failed twice, once on
another server's certificate (`UnknownIssuer`), once on a handshake timeout. The tests' server is given a port that a probe
socket bound and freed. *Measured*, same container: that port taken before the server binds it, by another server, fails
that test with `UnknownIssuer` 3 of 3; by a plain socket, with the handshake timed out 3 of 3; untaken, 0 of 3. In 54
suites run three at once (1 242 servers), one port was probed by two suites in one round and no bind failed: the race
is real but rare here, and a natural collision was not caught. The server cannot be bound on port 0 with its address
read back, so the fix is the server's. Raw rows: `docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE/` on `claude/work-ledger`
at `15bc1da78`; the collision's, `docs/queue/SWITCH-CLIENT-PORT-RACE/` at `cc73b14d4`.

### 7.5 The slow-link test under load (*measured*, 2026-12-24)

`a_frame_slower_than_the_silence_is_no_change` (two frames of 1 MiB through the slow-link relay, one datagram a
millisecond, the lab's 300 ms silence) counted a silence change in 9 of 210 suites run three at once. The cause is the
fixture. Each failure has 302–310 ms with no read by the client, while the client's loop ran (its last 10 ms tick
9–11 ms earlier) and no read was waiting to be handled. In the 7 where it was read, every datagram the relay had sent
had arrived (sent equal to quinn's `udp_rx`, 17–348 still queued). In the 6 where they were read, the relay's socket
from the server had dropped 1–15 datagrams (`/proc/net/udp`); some suites dropped and passed. *Theory:* the thread reading that
socket is descheduled on a loaded host and the socket's 212 992-byte buffer overflows. The lost datagram is resent
behind the relay's queue, so the stream waits with datagrams still arriving. The client is not changed. Its rule
counts a silence of stream reads, not of datagrams, as the product's `native_client::redial` does with its read hook.

`496d2799b` gives that socket a 4 MiB receive buffer (the kernel grants up to `net.core.rmem_max`: 4 194 304 here, so a
host with the common 212 992 gets nothing from it). The test then no longer meets a loss on the slow path, which it
never claimed to check. Interleaved, one cloud container (4 CPUs, debug build, loopback), before `a8119b19f`, after
`496d2799b`. Protocol pre-registered at `dcea2d291`, the mechanism run added at `e3b62b310` before it ran:

| three suites of one arm at once | before | after |
| --- | --- | --- |
| counted run, 18 rounds (seed 20261226): the slow-link test failed | 1 of 54 | 0 of 54 |
| mechanism run, 20 rounds (seed 20261227): suites whose relay socket dropped; their drops | 11 of 60; 3–84 | 0 of 60 |
| mechanism run: the slow-link test failed | 1 of 60, with 12 drops | 0 of 60 |

The counted run alone shows nothing: 1 of 54 before was under the 2–5 predicted. At the cause runs' 4.3 %, 0 of 54 has a
9 % chance even with no fix. The mechanism run shows the fix: no drop in 60 loaded suites after, against 11 of 60
before. With the read hook's silence restart removed, the fixed test fails 3 of 3. No other test failed in either arm.
Raw rows: `docs/queue/SWITCH-CLIENT-SLOW-LINK-LOADED/` on `claude/work-ledger`.

## For the owner, in plain words

The parts every version of the native client needs to survive a network change, whichever order is chosen later, are now
in the native client itself rather than only in the lab's test program: noticing the change, binding the new socket,
dialling again in the background with the browser's retries, asking again what was owed, dialling again after a long
silence, checking on return from the background whether the connection has timed out, and closing the old connection so
the server frees its place at once. Run through the same seven emulated switch cases as the lab's own reconnect, they
gave the same waits to within a few milliseconds, and every frame arrived correct. On top of them, moving the connection
would add very little code (about 4 lines, plus a network check not yet written); keeping the old connection alive while
the new one opens would add at least about 110 lines, plus parts no code has yet. No decision is asked of you here.
