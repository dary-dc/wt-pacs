# Does each switch arm do what the theory says, on an emulated switch?

*Pre-registered 2026-12-22, before the first counted run, by the session that runs it (it wrote neither the theory nor
the switch client). It runs `claude/native-migration-theory:docs/native/evidence/native-migration.md` (cited as *NM*, at
`18a08d1a4`) §5.1 I1–I4 and §5.2 as written, with the switch client `lab/switch-client/` at `3687932f5` (PR 585).
Labels: **source**, **derived**, **measured**, **theory** as in *NM*.*

*Corrected in place 2026-12-22, after the run's blind review: the switch client's D1 was not make-before-break on Wi-Fi
appears, so the verdict sent the phone run ahead with an arm below its best. D1 is fixed in the switch client and the
four Wi-Fi-appears cells are rerun (§The rounds, rerun); C0's fill is scoped and its consequence applied; two counts and
one cause are corrected and one count added. Each correction is marked where it stands; what it replaced follows *Was*.*

*Corrected in place 2026-12-23, after a reading of these rows (`docs/transport/evidence/switch-designs.md` at
`5b6df4623` §6 item 6, on `claude/switch-best-designs`): `emulated_rows.py` timed a pace wait from a frame's **last**
ask, and D1's re-ask on the new connection is logged as an ask, so D1's wait started after its dial and hid it. A wait
now runs from the frame's first ask, or from the switch when that came later (*NM* §5.3's statistic), with the frame's
landing time from the switch beside it (`land_ms`); every `runs.tsv` and `summary.tsv` linked here is recomputed from
the same rows. No run moves in or out of its band; D1's pace medians at `S_emul` 500 ms move (§The rounds, *The waits
from the first ask*).*

## The decision

Whether each arm of *NM* §4 — C0 (do nothing), D1 (reconnect), E-os (migrate on the OS's word), E-err (migrate on a
send error or silence) — moves or re-dials and starts its window again as the theory says, so that the phone's sitting
(*NM* §5.3) spends its rounds on time and not on finding a broken arm.

| outcome | leads to |
| --- | --- |
| every intervention as predicted, every arm's rows show its move or dial, no bound arm moved before its own action | the phone run as pre-registered |
| an intervention misses | its consequence in *NM* §5.1's last column is applied before the phone run (an arm struck, a formula recomputed) |
| an arm does not move, or a bound arm is moved by the route | that arm is fixed in the switch client, with its review, before the phone run |

The emulated waits are printed against *NM* §4's formulas with the emulated `S_emul`, `R` and `D` as a check of the
formulas only. **No time from here is a phone's** (the queue's rule: emulators show behaviour and order).

## The run, as written and where it is not

As *NM* §5.2: three namespaces (client, router, server), the client's links `wifi` and `cell`, netem 20 and 40 ms each
way, rate 50 Mbit/s on both, loss 0 and 1 % on `cell`; the server as built with `--raw-quic` and its defaults (the
dual-stack bind); the switch scripted (Wi-Fi lost: `wifi`'s address and routes removed, the default via `cell` after
`S_emul` = 0 or 500 ms; Wi-Fi appears: `wifi` added and the default moved to it, `cell`'s default removed `L` = 5 s
later); asks every 937 ms, and a fill; arms C0, D1, E-os, E-err (D0 only if I3 fails); 20 rounds per cell, each round
every arm once on a fresh connection warmed by 8 frames, the arms in a permutation from a seeded generator; `/proc/stat`
per second, nothing claimed from a second above 80 % on any core. Driver: `lab/switch-client/emulated.py`.

What the protocol leaves open or this host cannot do as written, fixed here before any counted run:

* **The host.** This session's container has no `sch_netem` (`Specified qdisc kind is unknown`) and no IPv6, so the
  server's dual-stack bind falls back to IPv4 there. The counted run is on GitHub's standard Linux runner, one runner per
  cell, all of a cell's rounds on one machine, by `.github/workflows/migration-arms-emulated.yml` on this branch (at `176e71c2c`, not carried into the release).
  The container ran dry runs only (no netem); none is counted.
* **Netem "each way".** One netem qdisc on each end of each link, the router's and the client's, each with the link's
  one-way delay and rate, and the loss on both ends of `cell` (1 % each way).
* **The networks' routing.** Each network has its own table, selected by a rule on its address, with an unreachable rule
  after it, as Android's netd does (*NM* §4, `RULE_PRIORITY_UNREACHABLE`). Without it a socket bound to `cell`'s
  address would keep reaching the server through `wifi`'s route once `cell`'s default is gone, so the old path of Wi-Fi
  appears would never end (the theory's review, its m2). "Removing `cell`'s default" is flushing `cell`'s table.
* **The frames.** `dbts_a1-q8-g8-cut`'s 56 frames by their sizes (71,966–88,142 bytes, 4,640,828 in all; coded here
  from the public set by `lab/av1/tools/ingest_coded.py`; `lab/switch-client/dbts_a1-q8-g8-cut.sizes.tsv`), filled with
  random bytes: the server and the client read lengths only.
* **When the switch comes.** After the 8th frame is whole: for the pace, after a further delay drawn uniformly in
  [0, 937) ms from the round's generator (a switch at a random moment of the reader's pace, logged per run); for the
  fill, at once (frames in flight).
* **Fill** runs on all three switches (§5.2 does not limit it; §5.3 runs it on Wi-Fi lost only).
* **Cells**: switch {Wi-Fi lost `S_emul` 0, Wi-Fi lost `S_emul` 500 ms, Wi-Fi appears} × loss {0, 1 %} × {pace, fill}:
  12 cells, 960 runs.
* **The arms' knobs**: the switch client's defaults (`--silence-ms 300`); C0 is `--mode none`; D1 is `reconnect`
  without `--zero-rtt`; E-os and E-err are `migrate --trigger os|stall`.
* **The server's path rows** are its own logs, unchanged: `quinn_proto` at trace for "migration initiated" (with the
  remote address) and "new path validated", and `series_server::transport::link` at debug for each pace ask's `cwnd`
  and `rtt_us`. **Who sent first from the new address** is read from a packet capture on the router.
* **I2's port-only change.** The switch client rebinds only when the route's source changes, so the port change is made
  in the router: nftables rewrites the client's source port both ways, statelessly. The server sees what a client rebind
  or a NAT rebinding shows it: the same address, a new port.
* **I3**: D1 with `--zero-rtt` on Wi-Fi lost; the server's handshake flight read from the router's capture, the full
  handshake of the first connection against the reconnect's.

What the head-to-head protocol's last review owes (its M1, m1, m2: the phone's polled fallback, where Q's lag enters,
the browser arm's held response) concerns the phone head-to-head only; none touches this run.

## Predictions (from *NM* §5.1 and §4; refuted as stated there)

| | predicted |
| --- | --- |
| I1 | C0 survives Wi-Fi lost; the server logs a migration to `cell`'s address and its next pace ask's `rtt_us` and `cwnd` start again (the RTT from 333 ms, the window from its initial value) |
| I2 | new IP: one new remote address, the window and RTT reset, on both binds; port-only: on the dual-stack bind the remote printed `::ffff:…` and the window reset, on an IPv4 bind the window kept |
| I3 | `0rtt_unavailable` or `0rtt_rejected`; a 1-RTT resumption, no certificate in the server's flight |
| I4 | E-err's socket reports `ENETUNREACH` at the first send after `wifi`'s address goes; quinn reports nothing before it |
| every round | each arm's rows show its move (E) or dial (D1), C0's the server's migration; no bound arm's datagram from the new address before its own action |
| waits | *NM* §4 per switch, with `R` 80 ms (`cell`) and 40 ms (`wifi`), `S_b` = `S_emul` (the client's only signal is the default's move), and `X` from a window reset to its initial value: printed, no claim |

*Corrected 2026-12-22, after the first interventions run and before any counted round:* this page first wrote the
initial value as 12,000 bytes (quinn's Cubic). The server's default controller is BBR (`server/src/transport/tuning.rs`,
`#[default] Bbr`), whose initial window is "`initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE`"
with "`const K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200;`" (quinn-proto 0.11.19 `congestion/bbr/mod.rs:534`, `:648`,
sha256 `60cf8196e8c1`): 240,000 bytes, more than any fixture frame. *NM* names no value, so no prediction of it moves;
the reader's `X` is now a frame paced inside that window (*derived*: `F/rate` to `F/rate + F × 333 ms / 240,000`).

## Results

### The interventions, first run (2026-12-22, runner; not counted for the rounds)

**Measured**, three runs each, `S_emul` 0, the switch 300 ms after the 8th frame (and at once for I1), rows in
[`runner-interventions-1/`](../../../lab/switch-client/rows/2026-12-22-emulated/runner-interventions-1/) (`runs.tsv`,
`summary.tsv` by `emulated_rows.py`). Fixtures: GitHub's `ubuntu-24.04` runner, 4 vCPUs (`host.txt`), netem as above,
the server and client release builds at `5d32299d8`; no core above 16 % busy in any second (`cpu.tsv`).

| | predicted | seen | verdict |
| --- | --- | --- | --- |
| I1 | C0 survives; migration; RTT and window start again | 6 of 6 `done`, one connection each; the server's "migration initiated remote=[::ffff:10.2.0.2]:…" at C0's next ask; that ask's row `cwnd=240000 rtt_us=333000` (before: `cwnd≈846,690`, `rtt_us≈48,000`) | as predicted |
| I2, new IP | reset on both binds | dual-stack: `[::ffff:10.2.0.2]`, IPv4 bind: `10.2.0.2`; on both the next ask after validation `cwnd≈245,650 rtt_us≈80,500` (from `≈846,690`) | as predicted |
| I2, port only | dual-stack: `::ffff:…`, reset; IPv4 bind: kept | dual-stack: `[::ffff:10.1.0.2]:new`, `cwnd=240000 rtt_us=333000`; IPv4 bind: `10.1.0.2:new`, `cwnd≈933,650 rtt_us≈48,500` (kept, `PathData::from_previous`) | as predicted: *NM* §2's dual-stack reading holds |
| I3 | 0-RTT refused; a 1-RTT resumption | 3 of 3 `conn=1 0rtt_unavailable` (no ticket allows early data); the resumption read in the container (the runner's capture kept 96 bytes, too few): the server's Initial decrypted, its ServerHello carries `pre_shared_key` on the reconnect and not on the first connection, 3 of 3 ([`container-I3/`](../../../lab/switch-client/rows/2026-12-22-emulated/container-I3/)), so no certificate is sent (RFC 8446 §2.2) | as predicted: D0 does not run |
| I4 | `ENETUNREACH` at the first send after the address goes; quinn silent before | 3 of 3: the next ask (575–580 ms after the switch) is that first send; `send_error … Network is unreachable (os error 101)`, then `change`, `move` 0.15 ms later; no `closed` or `write_error` row | as predicted |

**Found, an artefact of the emulation, fixed before the rounds.** The first datagram from the new address reached the
router 120 ms after the client's move (E-os, D1) where the link's one-way delay is 40 ms: the client resolved `cell`'s
gateway by ARP first, a round trip of the shaped link. A phone's cellular link has no ARP. Every link's neighbour is now
fixed (`neighbours()` in the driver); the rounds run after a second interventions run on that driver.

**Seen beside the predictions.** D1's old connection is closed from the new socket (the client rebinds before it
closes), so the server logs a migration for the dying connection: harmless, but D1 is not make-before-break, which
*NM* §4's "mobile to Wi-Fi" row assumes for it. *Fixed 2026-12-22*: while the old address stays, D1 now dials from a
second endpoint on the new socket and leaves the old connection on the old one until what it owes is whole (§The
rounds, rerun).

### The interventions, second run (2026-12-22, runner; the one the rounds follow)

**Measured**, as the first run with every link's neighbour fixed and the capture at 400 bytes for the single runs, at
`fc68c784d`, rows in [`runner-interventions-2/`](../../../lab/switch-client/rows/2026-12-22-emulated/runner-interventions-2/);
the same runner type, no core above 19 % busy in any second. Every verdict of the first run holds, 3 of 3 or 6 of 6:
I1 `cwnd=240000 rtt_us=333000` at C0's next ask after its migration to `[::ffff:10.2.0.2]`; I2 the reset on a new IP on
both binds, on a port-only change the reset on the dual-stack bind (`[::ffff:10.1.0.2]:new`, `cwnd=240000`) and the
window kept on the IPv4 bind (`cwnd≈933,650`); I3 `0rtt_unavailable` and, now read on the runner, a ServerHello with
`pre_shared_key` on the reconnect only; I4 `ENETUNREACH` at the next ask, nothing from quinn before it. With the
neighbours fixed the first datagram from the new address reaches the router 43 ms after the move (E-os, D1: the 40 ms
one-way delay), and C0's first frame after the switch takes 189–191 ms from its ask where it took 269–271 ms.

### The rounds (2026-12-22, runner run 50949525501, at `b76b09bcc`, the driver unchanged since the second interventions run)

**Measured**: 12 cells × 20 rounds × 4 arms, 960 runs, each cell on its own `ubuntu-24.04` runner (4 vCPUs), the arms
in each round in a permutation from the cell's seed (`order.tsv`). Rows: [`runner-cells/`](../../../lab/switch-client/rows/2026-12-22-emulated/runner-cells/)
(per cell `runs.tar.gz`, the server's path rows `server.log.gz`, `cpu.tsv`; `runs.tsv` and `summary.tsv` by
`emulated_rows.py` from the runs and the router's captures, which were not committed: they stay in run 50949525501's
artifacts until 2027-03-22, and the claims read from them say so; the rerun's are committed). **Where the host saturates**: it did
not; no core above 15 % busy in any second, so no round is set aside. An earlier run of the same cells (at `fc68c784d`)
lost its rows to a workflow fault and is not read.

**What each arm did** (the claim this run makes):

| | Wi-Fi lost, pace | Wi-Fi lost, fill | Wi-Fi appears, pace | Wi-Fi appears, fill |
| --- | --- | --- | --- | --- |
| C0 | 80/80 `done`, one connection; the server migrated it at its next ask | **78/80 never finished**: the connection closed at quinn's 30 s idle timeout (`closed conn=0 timed out`, 30.25–30.32 s into the run), the run ended at its own 120 s limit (*corrected*; *was*: "the client's 120 s limit"); the server never saw it from `cell` | 40/40, migrated at the next ask (*corrected*; *was*: 80/80, the cell has 40 runs) | 40/40, migrated |
| D1 | 80/80: dial at the default's move (`S_emul` + 1–3 ms), a resumed 1-RTT connection, owed frames re-asked | 80/80 the same | 40/40: dial at once; the old connection closed, not kept. **Fixed and rerun** (§The rounds, rerun): 40/40 make-before-break | 40/40 the same. **Fixed and rerun**: 40/40 make-before-break |
| E-os | 80/80: `move` at the default's move | 80/80 | 40/40 | 40/40 |
| E-err | 80/80: `move` on `ENETUNREACH` at its next send, or on 300 ms of silence when the send came during `S_emul` (no route yet: the move waits for the next trigger) | 80/80: on silence, 302–306 ms after the switch at `S_emul` 0 | 40/40: nothing until `cell`'s default goes at `L` = 5 s, then `move` on `ENETUNREACH` at its next ask | 0/40 moved: every fill ends inside `L`, on the old path |

No bound arm's datagram reached the router from the new address before its own `move` or `dial` (0 of 720, read from
the router's captures in run 50949525501's artifacts, which expire 2027-03-22; the reader first counted one, a link-local
address announced 1.5 s into a cell's first run, read as the switch: fixed, the switch's row is now picked by its time).

The two C0 fills that finished on Wi-Fi lost (`lost-0-loss0-fill/10-C0`, `lost-0-loss1-fill/01-C0`) saw the change 5.8
and 6.6 ms after frame 8's first byte (**measured**, from `rows.tsv`), inside the 3.3–509 ms of the 78 that did not, so
the moment of the switch does not set them apart. *Theory*, not checked against a capture: a datagram of frame 8 read
after the route moved was answered by an ACK, which left from `cell` and moved the connection as an ask would.

**The waits against *NM* §4** (*derived* bands from each run's own action time, `R` and `X` as above; a check of the
formulas only, not a time for a phone): pace, inside the band in 117/120 (C0), 118/120 (D1), 114/120 (E-os), 113/120
(E-err); of the 18 misses, 11 above it (8 of them at 1 % loss, a lost packet's resend) and 7 below. Fill: D1 inside in
117/120; E-os and E-err inside in 80/120 each: 39 below the band on Wi-Fi appears, where the frame in flight at the
switch kept arriving over `cell` (a median 22 ms to its last byte) instead of restarting from a reset window on `wifi`
as *NM* §4's "mobile to Wi-Fi" row has it for E-os, and 1 above at `S_emul` 500 ms (*corrected*; *was*: "the 40 below
the band all on Wi-Fi appears"). C0's fill: on Wi-Fi appears inside in 6 of 40 and below in 34, for the same reason as
E-os (*added*: this page reported E-os's and E-err's and not C0's); on Wi-Fi lost, the 78 runs above.

**The waits from the first ask** (*corrected* 2026-12-23; *derived* from the same rows and run 50949525501's captures,
the counts above reproduced exactly by the earlier rule first). 27 runs change their wait, all D1 at the pace: 11 and 9
in the two `S_emul` 500 ms cells, 2 at `S_emul` 0 with 1 % loss, 5 on Wi-Fi appears (the first run's D1, since
replaced by the rerun). Each band is drawn from the same ask, so it moves with the wait: the counts inside are
unchanged in every cell. D1's median pace wait at `S_emul` 500 ms is **263 ms** at 0 % loss and **217 ms** at 1 %
(*was* 108 and 108, against E-os's 190 and 315); its median band at 0 % loss is 248–368 ms (*was* 94–214). A median
across runs mixes asks made before the switch, timed from it, with asks made after it, so it reads where the seeded
pace put the asks, not the arm. The arms compare on the asks made in the first 600 ms after the switch, by their
landing time from it: at 0 % loss D1 12 of 12 and E-os 11 of 11 at **691–693 ms**, C0 13 at 703–1 051, E-err 11 at
724–855; at 1 %, D1 11 at 692–756, E-os 16 at 691–4 137 (one waited a probe timeout), C0 14 at 700–902, E-err 16 at
709–964. At `S_emul` 500 ms D1 and E-os land a frame together: neither is one `R` faster (*NM* §4: D1 − E-os in
`[−R, 0]`, here 0). **How a read of a switch times its waits**, the phone's sitting 3 included: from the frame's first
ask, or from the switch when that came later, never from a re-ask, and the arms paired on the landing time of the
frames asked before the action.

### The rounds, rerun: Wi-Fi appears with D1 make-before-break (2026-12-22, runner run 50964160084, at `3cf8ed38b`)

**What changed.** The switch client's D1, at `3cf8ed38b`: while the old address is still the host's (`still_assigned`
in `lab/switch-client/src/path.rs`), a second endpoint dials from the new socket and the old connection stays on the
old one, keeping what it owes when the dial returns (a pace's asks not yet whole; a fill's frames begun); every other
owed frame is asked on the new connection, and the old one closes once its frames are whole, or asks them on the new
one if it fails first. Its test (`a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish`, pace and fill)
fails on `45d4b9475`'s D1 and on three mutants (the old closed at once; nothing kept for the pace; nothing kept for the
fill). When the old address is gone, as on Wi-Fi lost, where `wifi`'s address is flushed before the default moves, D1
takes the branch it took at `45d4b9475` (close, rebind, dial, every owed frame asked again, now through `ask_again` with
the same list), and the existing reconnect tests pass unchanged: **the Wi-Fi-lost cells stand**. The reader holds a
frame D1 kept on the old connection to the old path's cost (*derived* from *NM* §4's "mobile to Wi-Fi" row: from the
switch, a pace's ask takes `R_c + X(F)` less the time it was already asked; a fill's frame anything from 0 to it, a wide
band that checks only that nothing extra is paid); its output on rows with no `keep` row is unchanged (checked on the
first run's Wi-Fi-appears rows).

**Measured**: the four Wi-Fi-appears cells as written, 20 rounds × 4 arms, 320 runs, the same seeds and so the same
orders (`order.tsv` identical), each cell on its own `ubuntu-24.04` runner (4 vCPUs), by the same workflow. Rows, the
router's captures (`captures.tar.gz`, 96-byte snap: headers only), `runs.tsv` and `summary.tsv`:
[`runner-cells-appears-2/`](../../../lab/switch-client/rows/2026-12-22-emulated/runner-cells-appears-2/). **Where the
host saturates**: it did not; no core above 11 % busy in any second.

| Wi-Fi appears | pace | fill |
| --- | --- | --- |
| D1 | 40/40 `done`, dial at once; the old connection kept frame 8 (in flight) in 4 runs and nothing in 36, and closed 41–149 ms after the dial, after every kept frame's last byte, in 40/40; no kept frame asked again; the server saw no migration of the old connection (*was*: one per run, its close sent from the new socket) | 40/40: frame 8 kept, its last byte before the old connection's close in 40/40, the new fill asked from the next frame; no migration of the old connection |
| C0, E-os, E-err | as the first run: 40/40 each; C0 migrated at its next ask, E-os moved at once, E-err nothing until `L` then `move` on `ENETUNREACH` | as the first run: 40/40 each, E-err 0/40 moved |

No bound arm's datagram reached the router from the new address before its own action (0 of 240, read from the
committed captures). Waits (*derived* bands, a check of the formulas only): pace inside in 39/40 (C0), 40/40 (D1), 39/40
(E-os), 35/40 (E-err); fill D1 40/40, the frame in flight now finishing over `cell` in a median 17 ms (loss 0) and 25 ms
(1 %) from the switch, where the first run's D1 fetched it again over `wifi` in a median 100 ms. C0, E-os and E-err on
the fill as the first run: 4, 2 and 2 of 40 inside, the rest below.

**Found, a limit of the fix.** The client's loop is held while it dials (as before the fix), so the keep list is read
from the events handled before the dial returned. On the fill, frame 8 was already whole in 38 of 40 runs when it was
kept, and the new fill asked from a frame the old connection had also delivered: a frame received twice (a median
87 KB per run, `twice=` in each run's `end` row). The pace is not touched (an ask owed at the dial is not answered
twice). It touches the fill on Wi-Fi appears only, which the phone run (*NM* §5.3) does not run.

**Verdict, scoped to this emulation** (Linux namespaces, quinn 0.11.19 at the lab's pin, the server's defaults, one
runner type, frames of `dbts_a1-q8-g8-cut`'s sizes):

* I1–I4 as predicted; D0 does not run (I3).
* E-os and E-err move as the theory says on every switch. D1 re-dials on every switch and, since the fix, is
  make-before-break on Wi-Fi appears as *NM* §4 times it: the old connection finished what it owed and closed after it in
  80 of 80 rerun runs. The binding holds: no passive move (0 of 720 in the first run, 0 of 240 in the rerun).
  (*Corrected*; *was*: "D1, E-os and E-err each move or re-dial as the theory says on every switch", which held for D1
  on Wi-Fi lost only: by the decision table's third row D1 is fixed in the switch client, and that fix's review comes
  before the phone run.)
* **C0 is a dead arm during a fill on Wi-Fi lost, in a client that sends no keep-alive** (the switch client sets none;
  quinn's default is none): with nothing ack-eliciting in flight the client sends no probe, the server's data goes to
  the old address, and nothing moves the connection until quinn's 30 s idle timeout closes it. *NM* §5.1 I1's
  consequence is applied for that state: §4's C0 column is struck for the fill, and the phone run (§5.3, whose fill is
  on Wi-Fi lost) runs no C0 fill round, each of which would spend up to the run's limit on a stall already shown here
  (78 of 80). At the reading pace C0 survives (I1) and stays an arm; I7 decides it on the phone. *Theory*, not run: a
  keep-alive under the idle timeout would move C0 at its first PING. (*Corrected*; *was*: "I7 on the phone decides it
  there", which left §5.3's C0 fill rounds in and did not scope the finding to a client with no keep-alive.)
  *Scoped 2026-12-25* ([`c0-fill-moves.md`](c0-fill-moves.md), both builds and their crosses on one runner): the
  deaths reproduce at `b76b09bcc` (18 of 20) and follow the server without quinn-proto's `bbr-min-rtt-from-start`
  (`ad291e2c1`), not the client; with that patch C0's fill moved by itself in 40 of 40, so the finding holds for a
  server without it; §5.3 runs C0 fill rounds again only on a server carrying it, which N's sitting 3 (B5, `0e3174c89`)
  is not, so N keeps none until it is (*corrected 2026-12-25*; *was* "§5.3 runs C0 fill rounds again"; earlier *was* "not reproduced at `b231eb140` … which change … is not
  tested").
* *NM* §4's Wi-Fi-appears rows overstate E-os's and C0's cost for a frame already in flight: the old path still delivers
  it. Make-before-break D1 pays nothing extra for it either (the fill's frame in flight: a median 17–25 ms where the
  first run's D1 took 100 ms). (*Corrected*; *was*: "The tool's D1 is not make-before-break; that row's D1 is not what
  the phone run would measure.")
* The pace waits fall inside §4's bands in 462 of 480 runs of the first run and in 153 of 160 of the rerun; the
  emulation gives no reason to change them before the phone run. (*Checked* 2026-12-23 with each wait from the
  frame's first ask: the same counts.)
* What goes to the phone run: D1 as fixed here (make-before-break while the old network stays), no C0 fill round until its server carries `ad291e2c1`, then C0 fill rounds (*corrected 12-25*: N's server B5 lacks it;
  *was* "C0 fill rounds on a server with `ad291e2c1`"), the
  rest as pre-registered. The phone harness carries the switch client's earlier D1 and needs the same fix.

## For the owner, in plain words

We built a small fake network inside one machine, with a pretend Wi-Fi and a pretend mobile link, and switched between
them 960 times while a test program downloaded the demo series in four different ways: doing nothing, reconnecting,
moving the connection when the system says the network changed, and moving it when sending fails. The point was to
find broken methods before spending time on the phone. The review of that run found one: when Wi-Fi comes back, the
"reconnect" method threw away the old mobile connection the moment it started the new one, instead of letting the
picture already on its way finish first, which is what the paper assumed and what the phone test would compare. We
fixed the test program and ran the Wi-Fi-comes-back cases again, 320 more switches: the picture on its way now
finishes over mobile data, the old connection is then closed, and everything new goes over Wi-Fi, every time. The
other methods behaved as predicted. The "do nothing" method works while the viewer keeps asking for pictures, but if a
whole series is downloading when Wi-Fi drops it gets stuck almost every time, because nothing tells the other end
where it went; so the phone test will not try it during a download, only while reading. Two smaller surprises: the
server starts a moved connection at a much larger speed allowance than the paper assumed, and when Wi-Fi comes back the
picture already on its way still arrives over mobile data, so moving costs less there than predicted. No timing here is
a phone's. The phone test can go ahead once this fix has been reviewed and the phone's copy of the program has the same
fix.

A correction, 2026-12-23: our counting started the reconnect's clock at its second request for a picture, after it had
already spent time reconnecting, so when the network vanished for half a second the reconnect looked about 80 ms
faster than moving the connection. Counted from the first request, the two deliver the picture at the same moment on
the link without loss, about 0.69 s after the switch. Nothing else in the results changes, and the phone test will
count the same way.
