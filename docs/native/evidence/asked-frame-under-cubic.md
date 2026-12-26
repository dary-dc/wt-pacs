# Under the server's `cubic-restart`, does a frame asked alone reach the Rust client without ~30 ms steps?

Pre-registered 2026-12-26 by the session that runs it, before the counted run; fixtures and limits: §Limits.
What it starts from: [`asked-frame-steps.md`](asked-frame-steps.md) §Results (run 51887324138, one emulator, `rmem_max`
262 144): under the server's `bbr` the carrier's `port` steps in 5 of 5 visits decode off (43.6 ms, 41 015 packets lost
in 100 asks, 1.51 sent a byte needed); under `bbr-bound` in none (14.3 ms, 14 784, 1.20). The steps are the server's
sends overrunning the Rust client's 256 KiB socket. The default proposed since is `cubic-restart` (PR 959), which no
Rust-client run had used.

## The decision

| outcome | leads to |
| --- | --- |
| **yes**: decode off, `cubic-restart` has no more visits in steps than `bbr-bound` and its median wait is at most 1.25× `bbr-bound`'s | the proposed default also cures the overrun; the app needs no controller of its own; the S23 sitting ([`../../app/evidence/link-total-cost.md`](../../app/evidence/link-total-cost.md)) can run on that default |
| **no** | its cost named (wait, asks in a step, packets lost, bytes sent a byte needed, fill) for the owner's choice between `cubic-restart` and `bbr-bound`; the sitting keeps `bbr-bound` |

This page changes neither the default nor the sitting.

## The run

[`asked-frame-steps.md`](asked-frame-steps.md)'s A/B as it stands, with a third arm: `lab/link-total-cost/android.sh`
with `ROUNDS=0`, `CONGESTION_ROUNDS=5` and `CONGESTION_ARMS="bbr bbr-bound cubic-restart"` (the server's existing
flag; no product code changed), workflow `rust-client-under-cubic.yml`. Each visit is `port`'s, 1 GiB, 20 asks each
after 300 ms idle, decode off then on, the server restarted before each visit with the controller the seeded order
draws (seed 20261225 + 100 + round, + 10 decode on):

| round | decode off | decode on |
| --- | --- | --- |
| 1 | `bbr-bound` `bbr` `cubic-restart` | `bbr-bound` `bbr` `cubic-restart` |
| 2 | `bbr` `cubic-restart` `bbr-bound` | `bbr-bound` `bbr` `cubic-restart` |
| 3 | `cubic-restart` `bbr-bound` `bbr` | `bbr-bound` `bbr` `cubic-restart` |
| 4 | `bbr` `bbr-bound` `cubic-restart` | `bbr-bound` `cubic-restart` `bbr` |
| 5 | `bbr-bound` `bbr` `cubic-restart` | `bbr` `bbr-bound` `cubic-restart` |

Read by `lab/link-total-cost/losses.py` over `out/congestion/`, as [`asked-frame-steps.md`](asked-frame-steps.md)
§What is read defines them: each visit's median wait, asks in a step (against the A/B's fastest tenth, every arm's
together, by 15 ms), visits in steps, the server's lost packets in the asks, bytes sent for each byte needed (the
asks' sums), and each visit's fill in s a GiB. A losing arm is checked once for its build: each visit's `server.out` (copied by `android.sh`) holds the
server's `transport=` line, which names the controller drawn.

## Predictions (*theory*, before the run)

Quinn's Cubic cuts its window to 0.7 at each congestion event and grows it again by Cubic's curve; BBR does not lower
its window for loss ([`../../transport/transport-conclusions.md`](../../transport/transport-conclusions.md) §1).
`cubic-restart` changes Cubic only when a loss closes a silence of four round trips, which an overrun of the receiver's
socket in mid-frame is not (`server/src/transport/restart.rs`), so here it should behave as Cubic.

* C1: decode off, `cubic-restart` loses under half of `bbr`'s packets in the asks. *Refuted* if not.
* C2: decode off, `cubic-restart` has no visit in steps and its asks in a step are within 10 of `bbr-bound`'s (of 100).
  *Refuted* if more.
* C3: its visit's median wait is under `bbr`'s in at least 4 of 5 rounds, decode off. *Refuted* if not.
* C4: it sends at most 1.25 bytes for each byte needed, decode off. *Refuted* if more.
* C5: its fill takes no more than 1.10× `bbr-bound`'s a GiB, decode off. *Refuted* if more (Cubic's cuts holding the
  window under what the loopback takes).

## Limits, stated before the run

One GitHub ubuntu-24.04 runner, its android-36 x86_64 emulator (swiftshader, 4 GiB, `rmem_max` 262 144), the Chromium
snapshot's WebView the workflow names, the demo's first set `dbts_a1`; server and carrier on the emulator, a loopback
between them. Times only between arms interleaved on this runner; none is a phone's, and no loss on this loopback is a
Wi-Fi's: nothing here says how `cubic-restart` behaves on Wi-Fi or a phone.
