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
| I1 | C0 survives Wi-Fi lost; the server logs a migration to `cell`'s address and its next pace ask's `rtt_us` and `cwnd` start again (the RTT from 333 ms, the window from 12,000 bytes) |
| I2 | new IP: one new remote address, the window and RTT reset, on both binds; port-only: on the dual-stack bind the remote printed `::ffff:…` and the window reset, on an IPv4 bind the window kept |
| I3 | `0rtt_unavailable` or `0rtt_rejected`; a 1-RTT resumption, no certificate in the server's flight |
| I4 | E-err's socket reports `ENETUNREACH` at the first send after `wifi`'s address goes; quinn reports nothing before it |
| every round | each arm's rows show its move (E) or dial (D1), C0's the server's migration; no bound arm's datagram from the new address before its own action |
| waits | *NM* §4 per switch, with `R` 80 ms (`cell`) and 40 ms (`wifi`), `S_b` = `S_emul` (the client's only signal is the default's move), and `X` from a window reset to 12,000 bytes: printed, no claim |
