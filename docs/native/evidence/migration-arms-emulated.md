# Does each switch arm do what the theory says, on an emulated switch?

*Pre-registered 2026-12-22, before the first counted run, by the session that runs it (it wrote neither the theory nor
the switch client). It runs `claude/native-migration-theory:docs/native/evidence/native-migration.md` (cited as *NM*, at
`18a08d1a4`) §5.1 I1–I4 and §5.2 as written, with the switch client `lab/switch-client/` at `3687932f5` (PR 585).
Labels: **source**, **derived**, **measured**, **theory** as in *NM*.*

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
  cell, all of a cell's rounds on one machine, by `.github/workflows/migration-arms-emulated.yml` on this branch.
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
*NM* §4's "mobile to Wi-Fi" row assumes for it.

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
