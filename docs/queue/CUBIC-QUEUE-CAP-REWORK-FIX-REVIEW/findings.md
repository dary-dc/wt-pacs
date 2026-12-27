# CUBIC-QUEUE-CAP-REWORK-FIX-REVIEW: findings

Blind review (this session wrote none of the page, the rework, its review or its fix) of `claude/cubic-queue-cap`
`639deb690..77ced7c30` (PR 1045, draft), against CUBIC-QUEUE-CAP-REWORK-FIX's brief and
`docs/queue/CUBIC-QUEUE-CAP-REWORK-REVIEW/findings.md`. Read 2026-12-27.

Fixtures: the trial's raw rows `lab/cubic-queue-cap/rows-{viewer,long}-2026-12-27.jsonl` (relay, ≤ 30 Mbit/s, one
Chromium build, no phone); the round model `docs/transport/cubic-on-a-deep-queue.py` (`shared()`; it ranks, it does not
size). This session's own scripts beside this file, no code from `drain_misses.py`, `sizes.py`, `bins10.py` or
`seeds24.py`: `recount.py` (every drain line binned at 8, 10, 16, 32 packets, packets = logged rate × least / 1452 as §7
defines them, derived; the two reads before each let-go; output `recount.out`) and `nb500.py` (the model's NB500 over 6
and 24 seeds; output `nb500.out`).

## Scope

`git diff --stat 639deb690 77ced7c30`: §7 of `cubic-on-a-deep-queue.md` (two hunks, both inside §7), `design.md`'s one
line, and the line doc's one status line (procedure step 7 asks it). Nothing else.

## Recomputed, held

* K1: 22 of 26 under 10 packets, 8 of 17 at 10–16, 0 of 12 at 16–32, 7.0–8.0 ms. R1D: 26 of 44 under 10, 0 of 14 at
  8–10, 14 of 24 at 10–32, 0 of 5 at 32 or more; of its 40, 27 by 6.8–15.6 ms and 13 by 19.0–129.7. R2I 34 of 36 at
  16–32, none under 16, 6.9–15.0 ms. WIFI-HELD 11 of 14 at 10–16, 22 of 121 at 16–32, none under 10, 2.2–4.4 ms.
  CELL-LONG 0 of 168, WIFI-LONG 0 of 169 (164 at 16–32). R1I 2 of 2 and CELL-HELD 4 of 172 over 32 packets.
* Let-gos: by excess (a read ≤ 1.45 × the least among the two) R1D 14 of 16, K1 14, R2I 16, WIFI-HELD 10; that read on
  ≥ 10 packets in R1D 7 of 14, K1 4 of 14; both reads on ≥ 10 packets in R2I 16 of 16, WIFI-HELD 10 of 10.
* NB500 (model): 24 seeds `cubic` median 47.8 (38.1–63.2), built 40.55 → 40.6 (23.4–47.6), A 35.0 (28.3–45.2); built −
  `cubic` −8.7 at six seeds (−9), −7.2 at 24 (−7).
* m1 closed (the model's B stated); m2 closed (both quiche descriptions verbatim against `211fce416`, fetched again by
  this session, the cut marked `[…]`; the `CLIENTS.md` line quoted as it stands, Chromium 148 not checked carried); m3
  closed (median and range over 24 seeds, unpaired said).
* Labels: the account "Theory, for the reads under 10 packets only, and not isolated"; the application-limited reading
  "untested"; `design.md` "theory and not isolated"; the plain words "a reading on paper, not proven". Read and right,
  but for B1.
* Merged onto `claude/release-v0` in a scratch tree (`402dbef18`, clean): comment budget ok, line docs within 12 288
  bytes (transport 12 287). The rest of the gate not run (doc only); CI not read.

## Blocker

**B1. The account is still given for R1D reads it does not fit.** §7: "It fits K1's 22 misses under 10 packets and
R1D's 26". The account is an excess of up to a quarter of the least plus the host's milliseconds; K1's 22 are 0.27–0.30 ×
its least. R1D's 26 misses under 10 packets run 0.25–4.85 × the least (`recount.py`, M): 10 of them are 19–130 ms, the
rate-fall misses the same paragraph names; the other 16 are 6.8–15.6 ms, 0.25–0.71 ×, and only 6 sit within K1's band
(≤ 0.30 ×). So the sentence counts as fitting at least 10 reads the page itself puts down to another cause, and the
CUBIC-QUEUE-CAP-REWORK-FIX brief's "the account limited to the reads it fits" is not met for R1D. Following it, "The
excess is about a quarter of the least, on either least" is said after a list that includes R1D's 19–130 ms.
*Does it move the verdict?* No (A by NB500, B by R1D's reset-sized second reads, both held). *Fix:* doc only, two
sentences of §7, CUBIC-QUEUE-CAP-REWORK-FIX-2.

## Minor

* **m1.** "Not explained" lists R2I, WIFI-HELD, K1 and R1D but not R1I, a viewer cell of the same trial: 18 of its 28
  reads on 10 packets or more miss (10 of 13 at 10–16, 6 of 13 at 16–32, 2 of 2 over 32), and 5 of its 16 let-gos have
  their near read on 10 or more (M); nor R2D's 2 of 4 at 16–32. The general clause covers them; the list should say
  "among them" or name R1I.
