# A larger first flight after a pause, a server restart and behind a short queue (2026-12-27)

**Measured**, by the protocol pushed first (`claude/work-ledger` `0091547fc`, 03:09:15 UTC; first counted row 03:09:33). Rows on
`claude/first-flight-pause-short-queue`: `lab/release-whole/rows/first-flight-pause-q50.jsonl` (`c1d2342c1`), `first-flight-q10.jsonl`
(`a89eaf935`), `first-flight-q32.jsonl` (`0d51fa23e`); harness `31ca6dde4` (`run.mjs` names the relay's queue in packets; `summary.py`
reads the pause's and restart's first picture and the overflowed packets). One server build, `claude/release-next` `edf816bd5`; four arms, read
off every row's banner: `iw12k` `congestion=cubic-restart` (12 000 B, the shipped default); `iw38k` `initial_window=38400`; `iw240k`
`initial_window=240000`; `bbr` (its own 240 000 B). Cellular link (103/19 Mbit/s, 46 ms RTT), 5 rounds, seeded order. 160 visits, 2 void
(`iw38k` `pause`, q10 round 4 and q32 round 2: relay late p99 4.84 and 1.23 ms). Every frame exact, no error shown, one dial a visit (two in `restart`).

~~**A correction to the parent page**: the relay's queue in every earlier run of this harness was 50 packets.~~ *Retracted 2026-12-27,
FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX* (read from the source and measured, `docs/queue/FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-REVIEW/findings.md` B1):
`link_impair.py` then set the packet limit to 0 whenever `--queue-ms` was given, so every row of this harness, the parent's and the three files above
included, ran behind **100 ms of the link, 1.29 MB**, as the parent page said; the `queuePkts` 10 and 32 in `first-flight-q{10,32}.jsonl` did nothing.
The 10- and 32-packet queues were run again as the protocol wrote them: **§Behind 10 and 32 packets** below, which replaces the table's six
"32 pkts" and "10 pkts" lines (kept, struck by this note: they are a third and fourth run behind 1.29 MB). The pause and restart cells stand, behind 1.29 MB.

## Medians, ms; paired difference against `iw12k` (pairs worse of 5)

| queue, cell | read | `iw12k` | `iw38k` | `iw240k` | `bbr` |
|---|---|---|---|---|---|
| 50 pkts, pause | first picture | 582 | 505 (−78, 0) | **387** (−195, 0) | 439 (−145, 0) |
| 50 pkts, pause | frame 64 after a 15 s idle | 150 | 152 (+2, 4) | 147 (−2, 0) | 184 (+33, 5) |
| 50 pkts, restart | first picture | 578 | 511 (−68, 0) | **394** (−182, 0) | 459 (−119, 0) |
| 50 pkts, restart | server back to fill | 4422 | 4340 (−77, 0) | 4227 (−197, 0: 4.5 %, under the 10 %) | 4860 (+438, 5: 9.9 %, just under the 10 %) |
| 32 pkts, open | first picture | 649 | 557 (−77, 0) | **421** (−231, 0) | 456 (−185, 0) |
| 32 pkts, jump | jump to frame 64 | 304 | 312 (+8, 5: under 50 ms) | 304 (−13, 2) | 269 (−18, 2) |
| 32 pkts, pause | frame 64 after the idle | 156 | 155 (−2, 0 of 4) | 148 (−8, 0) | 221 (+62, 5: **loss**) |
| 10 pkts, open | first picture | 603 | 512 (−79, 0) | **404** (−198, 0) | 420 (−178, 0) |
| 10 pkts, jump | jump to frame 64 | 315 | 309 (−7, 1) | 305 (−12, 0) | 686 (+373, 3) |
| 10 pkts, jump | fill | 5478 | 5401 (−82, 0) | 5270 (−210, 0) | 5621 (+143, 4: under 10 %) |
| 10 pkts, pause | frame 64 after the idle | 152 | 150 (−1, 2 of 4) | 146 (−6, 0) | 231 (+79, 5: **loss**) |

The first picture in the jump and pause visits, and fill in the open and jump visits, follow the same pattern at every depth
(`summary.py` on each file). Bytes delivered per byte needed: 1.02 (open, pause), 1.08–1.09 (jump) in all three `cubic-restart` arms at every depth; sent: 1.06 (open), 1.02 (pause), 1.13 (jump), 1.11 (restart); `bbr` up to 1.97 (derived, `docs/queue/RELAY-BYTES-BALANCE/page.md`).

**Overflowed packets** (all behind 1.29 MB, corrected 2026-12-27): 1 850–1 860 a fresh connection in every `cubic-restart` arm, in all three files alike (0 in every pause visit,
twice that in `restart`, two connections). A drop log on two uncounted visits (`iw12k`, `iw240k`, q10 open) puts ~1 840 of them in one
0.4 s spell, the same in both: slow start overrunning the link, not the first flight. `bbr` overflows 13 000–40 000.

**Predictions** (*derived*, pre-registered): P1, the ask after the pause ties across `cubic-restart` arms (the controller keeps its window
over an idle spell): **held**, −2 ms. P2, no restart loss: **held**. P3 and P4 as first read (−231 and −198 ms) were
read off rows behind 1.29 MB, not 32 and 10 packets (corrected 2026-12-27); read again on the new rows in §Behind 10 and 32 packets.

**Verdict, with its scope** (the short-queue clause corrected 2026-12-27 on the new rows): after a pause and a restart, behind 1.29 MB, neither
`iw240k` nor `iw38k` loses; behind 32 and 10 packets, `iw240k` loses in no cell and `iw38k` loses behind 10 (§Behind 10 and 32 packets).
By the protocol, **240 000 is proposed**. `bbr` loses the ask
after a pause (+62 and +79 ms, 5 of 5, behind 32 and 10 packets); its refill after a restart is +438 ms in 5 of 5, 9.9 %, a hair under the bar (`summary.py` flags it on the 50 ms floor alone). **Limits**: one 4-core cloud
container, headless Chromium, software WebGL, a userspace relay on loopback, no other flow on the link; one synthetic series of 0.97 MB a frame;
no phone, no real path; Wi-Fi not run (time went to the drop log). Container times compared only between these interleaved arms.

**Not balanced, and its row**: the relay's delivered bytes (1.02 × needed) leave no room for ~1 850 dropped full packets to be sent again
(2.7 MB, 4 % of the needed bytes), so either the bytes read or the overflow count does not mean what its name says. The "bytes per byte
needed" figures quoted across this harness rest on it: RELAY-BYTES-BALANCE is appended. (*corrected 2026-12-27, RELAY-BYTES-BALANCE*: both counts are right: both are delivered bytes, the resends inside them and the dropped copies not, so the server sent ≈ 1.06 × needed; `docs/queue/RELAY-BYTES-BALANCE/page.md`.)

## Behind 10 and 32 packets (FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX, 2026-12-27)

**Measured**, the protocol's runs 2 and 3 as written (`0091547fc`: cells `open`, `jump`, `pause`, 5 rounds, the same seeds, so the same visit order),
after the relay was made to refuse `--queue-pkts` beside `--queue-ms` and `run.mjs` to pass one (`claude/first-flight-pause-short-queue`
`4a6a732ce`). Rows: `lab/release-whole/rows/first-flight-q10-pkts.jsonl` (`f57ec04a7`), `first-flight-q32-pkts.jsonl` (`b6a80f592`); each row's
`queue` says `10 pkts` or `32 pkts`. The same build, arms (read off every banner) and fixture (seed 7, 61 858 122 B, its sum checked). 120 visits,
0 void (relay late p99 at most 0.21 ms); every frame received was exact, no error shown. The q10 runner hit this session's time limit after 47
rows and was resumed from its file (the harness skips visits already written; a visit in progress at the cut was made again whole).
**The queue ran as named**: median overflowed packets a fresh `cubic-restart` connection ~100 behind 10, ~630 behind 32, ~1 850 behind 1.29 MB.

| queue, cell | read | `iw12k` | `iw38k` | `iw240k` | `bbr` |
|---|---|---|---|---|---|
| 32 pkts, open | first picture | 566 | 489 (−84, 0) | **372** (−198, 0) | 424 (−153, 0) |
| 32 pkts, open | fill | 6544 | 6477 (+130, 3) | 6416 (−105, 1) | 5391 (−1189, 0) |
| 32 pkts, jump | jump to frame 64 | 360 | 341 (−6, 2) | 369 (+9, 3) | 701 (+341, 5: **loss**) |
| 32 pkts, jump | fill | 6663 | 6696 (+33, 4) | 6541 (−111, 1) | 6056 (−457, 1) |
| 32 pkts, pause | first picture / frame 64 after the idle | 571 / 193 | 487 / 186 | **375** / 194 (−187, 0 / −11, 1) | 381 / 184 |
| 10 pkts, open | first picture | 1762 | 2032 (+350, 4: **loss**) | **567** (−1223, 0) | 461 (−1304, 0) |
| 10 pkts, open | frames shown in the visit's 60 s | 30 of 64 | 33 | 34 | 64, fill 5839 |
| 10 pkts, jump | jump to frame 64 | 2122 | 4085 (+1151, 4: **loss**) | 920 (−1202, 1) | 723 (−1404, 1) |
| 10 pkts, jump | frames shown in 60 s | 33 of 64 | 29 | 34 | 64, fill 7357 |
| 10 pkts, pause | first picture / frame 64 after the idle | 621 / 2371 | 1866 (+1190, 5: **loss**) / 1645 | 506 / **431** (−1938, 0) | 477 / 231 |

**Behind 10 packets no `cubic-restart` arm fills in the visit's 60 s**, the shipped default included: 28 to 60 frames of 64 in 30 of 30
open and jump visits, 28 of them under 40, ~4 Mbit/s of the link's 103, with ~100 packets overflowed in ~23 000 delivered (0.45 %). *Derived*, not measured:
a loss-based controller at 0.45 % loss and 46 ms is held near 1.22 × 1 452 B × 8 ÷ (46 ms × √0.0045) ≈ 4.6 Mbit/s (Mathis et al., 1997), which
is what ran; what makes the loss that frequent behind a queue of 10 (bursts larger than the queue, not the window) is not read here. `bbr` fills
there in 5.8 s, but overflows ~2 packets for every one delivered (92 000 in 44 000, open; 90 000 behind 32): it sends ~3 × what it delivers, losses
on overflow by the protocol's 5 % bar at both depths (the review's m1; behind 1.29 MB it lost on overflow too, +0.36 to +0.87 of delivered packets, and
on delivered bytes +0.06 in `restart`). `iw240k`'s overflow is within the bar of `iw12k`'s at both depths (643 v. 613; 105 v. 110).
`iw38k`'s losses behind 10 packets are against an `iw12k` that itself never fills: within the collapse, not a cost of its flight (*derived*).

**Predictions on these rows**: P3 (32 packets: `iw240k` gains the first picture by 100 ms or more, no loss in jump or pause, overflow within
the bar): **held**, −198 ms, jump +9 (3 of 5), the ask after the pause −11. P4 (10 packets: the gain shrinks or ties, more overflow; refuted
and a loss if `iw240k` loses any read): **refuted in the arm's favour**: −1 223 ms and every read better, overflow equal; but every
`cubic-restart` arm stalls there.

**Verdict on the new rows, by the protocol's rule**: `iw240k` loses in no cell behind 32 or 10 packets; `iw38k` loses behind 10. The rule's
first outcome holds: **240 000 is proposed**. Scope: one cloud container, a userspace relay, one flow, one synthetic series, no phone. The
stall behind 10 packets is the default's as much as any arm's; SHORT-QUEUE-FILL-CAUSE is appended for it.

## For the owner, in plain words

*Corrected 2026-12-27*: the "10 or 32 packets" below first ran behind a deep buffer by mistake; both were run again and the conclusion
holds, with one new finding: behind a 10-packet buffer our server, at any start size, delivers only about half the series in a minute (~4 of
103 Mbit/s), where `bbr` delivers all of it in 6 s. A 240 000-byte start is still never worse: it shows the first picture 1.2 s sooner there,
0.2 s sooner behind 32 packets. Why the default stalls is now a row of its own.

The cases where a bigger start could have hurt were tried: a reader who stops for 15 seconds and then asks for a far frame, a server that
restarts mid-load, and a link whose buffer holds only 10 or 32 packets. The 240 000-byte start lost in none of them. The first picture stayed
about a fifth of a second sooner (from ~600 to ~400 ms on this cellular-like link), and the jump, the ask after the pause and the refill after a
restart came out the same or a little better. The pause does not resend a big burst, because our controller keeps its pace over an idle
spell. These are cloud-machine times, not a phone's. The word asked: **make 240 000 the initial window under `cubic-restart`?**
