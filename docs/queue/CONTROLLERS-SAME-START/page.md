# CONTROLLERS-SAME-START: which controller the demo runs (measured 2026-12-27)

**Decision.** Which congestion controller the demo runs, for the fastest load and steps; the two that lose least go to the phone.
**Answer, by the protocol's rule as written: `bbr-bound` (8 reads lost of 64), then `bbr` (11); `cubic-restart` at 240 000 B lost 24,
at 12 000 B 28.** The phone sitting takes `bbr-bound` and `bbr`, both at a 240 000 B start (`docs/queue/PHONE-SITTING-C.md`, restated).
No default changed.

Protocol: `docs/queue/CONTROLLERS-SAME-START/protocol.md`, ledger `3fb5686a6`, pushed at 20:04:11 UTC, 27 s before the first counted visit (20:04:38Z); tool
`claude/controllers-same-start` `6014b8b55`. Rows and the verdict: `lab/controllers-same-start/rows/<link>.jsonl` and `summary-2026-12-27.md` at
`b7457fe7e`, `summary.py` over the eight files. Labels: **measured** (these rows), *derived*, *theory*.

## Fixture and its limits

One build, `claude/release-next` `edf816bd5`'s server and client, built in the rig tree `claude/first-flight-pause-short-queue` `751595282`
(`server/`, `client/`, `Cargo.*` byte-identical to `edf816bd5`) with `claude/relay-bytes-balance` `b934dbec1` merged locally (relay blob `282dc79ef`).
Arms, each proved by its banner on all its rows: **B** `initial_window=240000,congestion=bbr`; **BB** `initial_window=240000,congestion=bbr-bound`;
**C** `initial_window=240000,congestion=cubic-restart`; **C12** `congestion=cubic-restart`. Series: 16 synthetic 1024×1024 12-bit frames, lossless HTJ2K,
15.5 MB. Links as the protocol names them (`ord` 30 Mbit/s, 26 ms, 100 ms queue; `deep` 725 ms; `w3d`, `w4d` the recorded driving windows behind
≈ 725 ms; `wifi` 35 Mbit/s with 4 ms ordered jitter, assumed Wi-Fi-like; `l01`, `l05`, `l1` `ord` with 0.1, 0.5, 1 % iid loss).
960 counted visits, 6 rounds × 20 a link, interleaved by the seed; **25 void** (relay self-timing p99 over 1 ms: `w4d` 12, `wifi` 8, `w3d` 2, `l01` 2,
`ord` 1). They lean to B: 10 of the 25 (6 of its 30 on `w4d`, 3 on `wifi`), against C 7, C12 6, BB 2. 0 errors, every frame exact. Where a void leaves 5 pairs, the rule's "all but one" was used; where it leaves fewer, the rule gives no verdict and the table says "no verdict for" the arms in such a pair. *Sensitivity* (not the rule; the blind review's recount with the voids counted too): B 12, BB 8, C 25, C12 28 lost, the same two arms.
The host: one 4-core cloud container, loopback under a userspace relay (exact to 50 Mbit/s; every link here at or under 35), headless Chromium,
software WebGL; recorded rates replayed, not a radio; no phone. Times compare the arms with each other here and none is a phone's or a reader's wait.

## The table: link by cell (measured; winners = the arms that lose no read there and have 5 pairs with every other arm; in brackets the nearest loser's median against the best)

| cell | ord | deep | w3d | w4d | wifi | l01 | l05 | l1 |
|---|---|---|---|---|---|---|---|---|
| opening | B,BB (+77 ms, ×1.14) | C (+38 ms, ×1.07) | BB,C (+153 ms, ×1.10) | none clear (+256 ms, ×1.22); no verdict for B,C,C12 | C,C12 (+66 ms, ×1.12) | B,BB,C (+155 ms, ×1.27) | B,BB,C (+122 ms, ×1.23) | B,BB,C (+948 ms, ×2.76) |
| fill | tie | tie | tie | no verdict for B,BB,C,C12 | tie | B,BB (+2412 ms, ×1.55) | B,BB (+12940 ms, ×3.97) | B,BB (+20553 ms, ×5.68) |
| jump | C,C12 (+103 ms, ×1.16) | B,BB (+1899 ms, ×3.46) | B,BB (+1996 ms, ×1.76) | tie | BB,C,C12 (+196 ms, ×1.41) | C,C12 (+170 ms, ×1.27) | BB (+144 ms, ×1.18) | B,BB (+2036 ms, ×3.63) |
| steady scroll, steps on time | tie | B,BB (6 vs 15 steps) | B,BB (2 vs 5 steps) | tie | tie | B,BB (9 vs 15 steps) | BB (4 vs 15 steps) | B,BB (1 vs 15 steps) |
| steady scroll, wait at the stop | tie | B,BB (+1761 ms) | B,C,C12 (+205 ms, ×1.67) | tie | tie | B,BB (+1828 ms) | BB (+1134 ms) | B,BB (+10471 ms) |
| fast scroll, steps on time | tie | tie | tie | no verdict for B,BB,C,C12 | no verdict for B,BB,C,C12 | tie | tie | tie |
| fast scroll, wait at the stop | B,BB,C12 (+177 ms, ×1.13) | B,BB (+2004 ms, ×2.46) | tie | none clear (+280 ms, ×1.18); no verdict for B,BB,C | no verdict for B,BB,C,C12 | B,BB (+1347 ms, ×1.96) | BB (+388 ms, ×1.26) | B,BB (+9205 ms, ×7.16) |
| step after 12 s | BB,C,C12 (+30 ms, ×1.10) | tie | B,BB,C12 (+109 ms, ×1.09) | tie | B,C,C12 (+48 ms, ×1.18) | tie | tie | B (+131 ms, ×1.40) |

Bars (protocol): opening and the pause step 5 % and 27 ms, jump and stop waits 8.3 % and 61 ms, fill 3.3 % and 138 ms, steps 1; a loss needs both and
5 of 6 rounds. Per-arm medians and every pair's difference with its count of worse rounds: `summary-2026-12-27.md` §Medians and pairs.

**Where the two for the phone lose (measured).** BB: `ord` jump (738 against C12's 636 ms), `deep` opening (582 against C's 544), `w3d` steady-scroll
stop (508 against 303), `w4d` opening (1 429 against 1 172), `wifi` opening (626 against 560) and pause step (311 against 263), `l01` jump (848 against
624), `l1` pause step (461 against B's 329). B: the same `ord`, `deep`, `l01` and `wifi` opening cells, `ord` pause step, `w3d` opening (1 674 against
1 521), `wifi` jump (676 against BB's 517), and four on `l05` (jump 956 against 812; steady scroll 4 of 15 steps on time against 15, its stop 1 137 ms against 3).
**Where Cubic loses (measured):** every deep-queue jump and steady scroll (`deep` jump 2 694 against 773 ms, ×3.5; `w3d` ×1.8), and every lossy fill
and scroll (`l1` fill 24.9 s against 4.4 s, ×5.7; `l05` ×4.0; `l01` ×1.55). C12's 12 000 B start costs the opening wherever the window, not the rate, sets
it (`ord` +175 ms against B, `l1` +948 ms against C).

**The server's cost (measured, reported, not weighed), per visit, median over the link's cells.** Bytes sent per byte needed: B and BB 1.02 on `ord`,
`deep`, `l01`; B 1.27 on `l05` against BB 1.03; C 1.13–1.18 on the 100 ms links and **1.60 on `deep`** (C12 1.59). Bottleneck queue p50 / p99:
B and BB 51 / 55 ms on `deep`, C 608 / 724 (the whole queue); on the recorded windows B 231 / 1 463, C 629 / 1 920 (`w3d`); under loss Cubic's queue
stays near empty (p50 1–3 ms). Processor time: 220–430 ms a visit for B and BB, 260–500 for C and C12 (C's longer lossy visits included: a visit's time,
not a byte's).

## Predictions against the rows

1. *Opening, B = BB = C on the lossless links:* **refuted on `ord`** (C +83 ms against B, 6/6) and on `w4d`/`wifi` C is ahead of BB by median only, no C-over-BB loss judged (`w4d`: C has 4 pairs; `wifi`: C beats BB in fewer than 5 rounds); the losses the rule gives there are BB to B and C12 on `w4d`, BB and B to C12 on `wifi`; C12 losing
   the opening on `ord` **held** (+175 ms, 6/6), and on `w3d`/`w4d` it is not the tie predicted on `w3d` (C12 +184 ms against C, 5/5).
2. *Fill:* the lossless tie **held**; B fastest on `l1` **held** (and BB with it, a tie at 0.1, 0.5 and 1 %, so the 2 % round bound did not cost the fill:
   the *derived* one-round-in-five was wrong or the bound regrows fast enough). Cubic's fills 6.8, 17.3, 24.9 s against Mathis's ≈ 9, 19, 27 s.
3. *Deep-queue jump:* C loses on `deep` **held** (×3.5) and on `w3d`; on `w4d` a tie. On `ord` and `wifi` C ties or wins **held**.
4. *Steps:* the fast scroll ties everywhere **held**; the steady one ties where the link keeps up and Cubic loses it behind a deep queue or under loss.
5. *Pause step, C = C12:* **held** (no C12 loss to C; both lose to B on `l1`).
6. *Bytes, B over C on `ord` and `wifi`:* **refuted** at this rate (B 1.02 and 1.08 against C 1.14 and 1.18); C over B on `deep` **held** (1.60 against 1.02).

## Not settled here

The recorded links' voids (`w4d` 12 of 120); the `wifi` link is a guess at Wi-Fi's bunching, not a recording; B's `l05` scroll loss is one link's
(it is the loss-blind window flooding the queue; quinn's `bbr` sent 1.27 per byte needed there, `bbr-bound` 1.03); one series, one flow.
BBRv3 for quinn (PR 2481) is not an arm: a draft, its commits of 2026-11-15, its maintainer on 2026-12-09: "There's also a draft-07 out now, but I'd be
okay with merging this at -06 too." (read 2026-12-27).

## For the owner, in plain words

Four ways for the server to pace its sending were tried on eight simulated links, the same viewer and pictures each time. The one that loses least is
`bbr-bound` (BBR with a rule that backs off when a round loses more than 2 %), then plain BBR. Cubic, today's candidate, keeps a deep network buffer full,
so behind one a jump waits 2.7 s instead of 0.8 s; and under random loss it loads 1.5 to 6 times slower. Starting Cubic with 12 000 bytes instead of
240 000 makes the first picture later still. BBR and `bbr-bound` mostly tie; `bbr-bound` wins where loss made plain BBR flood the queue. Their losses
are small (a tenth of a second here and there). These are a cloud machine's times, not a phone's: the phone sitting compares the two.
Owner decision: run the demo on `--congestion bbr-bound --initial-window-bytes 240000` until the phone sitting reads them, or wait for the sitting.
