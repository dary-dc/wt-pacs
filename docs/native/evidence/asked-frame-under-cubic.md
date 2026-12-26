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

## Results, 2026-12-26 (*measured*: the three arms interleaved on one runner)

Run 51931368091 at `0a0e873df` (the page above pushed in that commit, before the run): five rounds, 30 visits, every
ask answered (600), **no miss**; each visit's `server.out` names the controller its order drew (`transport=congestion=…`),
so no arm lost to its build. Fixtures as §Limits, WebView 162.0.8232.0, `rmem_max` 262 144, a runner of 4 processors.
Rows: [`run-51931368091-0a0e873df/`](asked-frame-under-cubic/run-51931368091-0a0e873df/) (`cc-losses.jsonl`, its verdict,
`visits.tar.gz` with each visit's `path.jsonl.gz` and `server.out`). The wait is the median over the five visits of
each visit's median; the counts are sums over 100 asks; the fill the median over visits. The run's `cc-losses-verdict.json` names
`wait_ms_median` for the median over every ask, pooled (`cubic-restart` 14.7 ms, `bbr` decode on 48.5): not this page's
number, which is the median of visit medians (13.4, 51.3).

| server | decode | wait, ms [the five visits'] | visits in steps | asks in a step, of 100 | lost packets | sent a byte needed | fill, s a GiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `bbr` | off | 40.4 [17.5–41.9] | 4 | 66 | 39 135 | 1.49 | 10.03 |
| `bbr-bound` | off | 16.5 [14.8–17.7] | 0 | 26 | 14 016 | 1.19 | 8.74 |
| `cubic-restart` | off | 13.4 [11.6–18.2] | 0 | 27 | 14 185 | 1.19 | 7.89 |
| `bbr` | on | 51.3 [36.6–58.2] | 4 | 57 | 31 723 | 1.40 | 24.18 |
| `bbr-bound` | on | 33.6 [32.4–36.0] | 0 | 31 | 9 927 | 1.14 | 22.61 |
| `cubic-restart` | on | 39.2 [35.4–42.4] | 2 | 47 | 16 131 | 1.21 | 21.57 |

By round, decode off, the visit's median wait: `cubic-restart` 12.2, 13.4, 17.7, 11.6, 18.2 ms; `bbr` 17.5, 41.8, 41.9,
40.4, 38.5; `bbr-bound` 17.7, 14.8, 16.1, 16.5, 17.1. Decode on, `bbr-bound`'s wait is under `cubic-restart`'s in each
of the five rounds (32.4–36.0 against 35.4–42.4). `bbr` and `bbr-bound` here match the earlier A/B on another runner
(43.6 and 14.3 ms decode off, [`asked-frame-steps.md`](asked-frame-steps.md) §Results).

* **C1 holds:** `cubic-restart` loses 0.36 of `bbr`'s packets decode off (14 185 against 39 135).
* **C2 holds:** no visit in steps; 27 asks in a step against `bbr-bound`'s 26.
* **C3 holds:** its visit's wait is under `bbr`'s in 5 of 5 rounds.
* **C4 holds:** 1.19 sent a byte needed, as `bbr-bound`'s.
* **C5 holds:** its fill is 0.90 of `bbr-bound`'s (7.89 against 8.74 s a GiB), the fastest of the three.

The rows were read with `losses.py` over a copy of `out/congestion/` alone: with no protocol arm run (`ROUNDS=0`) the
first A/B restart stops the first server before it writes its samples, so `out/path.jsonl.gz` holds `cat`'s error and
`losses.py`'s fallback to it fails; every A/B visit reads its own server's file, so no row moves. Since 2026-12-26 `losses.py` reads
that file only when a visit has none of its own, so the whole `out/` reads as it is.

## Verdict

**Yes, decode off** (the decision's rule): under `cubic-restart` a frame asked alone reaches the Rust client without
the ~30 ms steps — no visit in steps, 13.4 ms against `bbr`'s 40.4 and `bbr-bound`'s 16.5, the same losses and bytes
sent as `bbr-bound`, the fastest fill. The proposed default cures the overrun as well as the bound does, so the app
needs no controller of its own, and the S23 sitting can run on that default.

**Decode on, `bbr-bound` is ahead**, outside the rule: 33.6 against 39.2 ms in each of five rounds, 0 against 2 visits in
steps, 9 927 against 16 131 lost; `cubic-restart` still beats `bbr` there (51.3 ms, 4 visits). Both share a residue no
controller removes: 26–31 asks in a step and 1.14–1.21× a byte needed, the Rust client's socket still dropping
([`rust-client-drain.md`](rust-client-drain.md): no client-side change found). *Scope:* one emulator on one runner, a
loopback, a 256 KiB socket; nothing about Wi-Fi or a phone, where the server is not expected to overrun the client this
way (*theory*).

## In plain words, for the owner

A frame asked on its own came late through the app's network code because the server's current way of pacing (`bbr`)
sent faster than that code could take in, and the overflow was sent again after about 30 ms. We had already seen that
the server's loss-bounded mode fixes this; the question here was whether the mode proposed as the next default,
`cubic-restart`, fixes it too. It does: with the viewer's decoding off, the frame arrives in about 13 ms instead of 40,
the server sends 19 % extra instead of 49 %, and the whole load is the fastest of the three. With decoding on, the
loss-bounded mode is somewhat better (34 ms against 39), but both beat today's default. So adopting `cubic-restart` as
the default would not need a special mode for the app, and the phone sitting can use it. This was measured on one
emulator, not on a phone or Wi-Fi.
