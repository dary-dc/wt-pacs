# A larger first flight after a pause, a server restart and behind a short queue (2026-12-27)

**Measured**, by the protocol pushed first (`claude/work-ledger` `0091547fc`, 03:09:15 UTC; first counted row 03:09:33). Rows on
`claude/first-flight-pause-short-queue`: `lab/release-whole/rows/first-flight-pause-q50.jsonl` (`c1d2342c1`), `first-flight-q10.jsonl`
(`a89eaf935`), `first-flight-q32.jsonl` (`0d51fa23e`); harness `31ca6dde4` (`run.mjs` names the relay's queue in packets; `summary.py`
reads the pause's and restart's first picture and the overflowed packets). One server build, `claude/release-next` `edf816bd5`; four arms, read
off every row's banner: `iw12k` `congestion=cubic-restart` (12 000 B, the shipped default); `iw38k` `initial_window=38400`; `iw240k`
`initial_window=240000`; `bbr` (its own 240 000 B). Cellular link (103/19 Mbit/s, 46 ms RTT), 5 rounds, seeded order. 160 visits, 2 void
(`iw38k` `pause`, q10 round 4 and q32 round 2: relay late p99 4.84 and 1.23 ms). Every frame exact, no error shown, one dial a visit (two in `restart`).

**A correction to the parent page** (*read from the source*): the relay's queue in every earlier run of this harness was **50 packets**
(`link_impair.py`'s `--queue-pkts` default, binding before `--queue-ms 100`): 72.5 KB, 5.6 ms at 103 Mbit/s, not 1.29 MB. The
240 000 B flight already ran behind a queue a third its size, and gained.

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

**Overflowed packets**: 1 850–1 860 a fresh connection in every `cubic-restart` arm, at 10, 32 and 50 packets alike (0 in every pause visit,
twice that in `restart`, two connections). A drop log on two uncounted visits (`iw12k`, `iw240k`, q10 open) puts ~1 840 of them in one
0.4 s spell, the same in both: slow start overrunning the link, not the first flight. `bbr` overflows 13 000–40 000.

**Predictions** (*derived*, pre-registered): P1, the ask after the pause ties across `cubic-restart` arms (the controller keeps its window
over an idle spell): **held**, −2 ms. P2, no restart loss: **held**. P3, at 32 packets `iw240k` still gains the first picture, no loss: **held**,
−231 ms. P4, at 10 packets the gain shrinks or ties, more overflow: **refuted in the arm's favour**: −198 ms, overflow equal.

**Verdict, with its scope**: `iw240k` loses in no cell; neither does `iw38k`. By the protocol, **240 000 is proposed**. `bbr` loses the ask
after a pause (+62 and +79 ms, 5 of 5, behind 32 and 10 packets); its refill after a restart is +438 ms in 5 of 5, 9.9 %, a hair under the bar (`summary.py` flags it on the 50 ms floor alone). **Limits**: one 4-core cloud
container, headless Chromium, software WebGL, a userspace relay on loopback, no other flow on the link; one synthetic series of 0.97 MB a frame;
no phone, no real path; Wi-Fi not run (time went to the drop log). Container times compared only between these interleaved arms.

**Not balanced, and its row**: the relay's delivered bytes (1.02 × needed) leave no room for ~1 850 dropped full packets to be sent again
(2.7 MB, 4 % of the needed bytes), so either the bytes read or the overflow count does not mean what its name says. The "bytes per byte
needed" figures quoted across this harness rest on it: RELAY-BYTES-BALANCE is appended. (*corrected 2026-12-27, RELAY-BYTES-BALANCE*: both counts are right: both are delivered bytes, the resends inside them and the dropped copies not, so the server sent ≈ 1.06 × needed; `docs/queue/RELAY-BYTES-BALANCE/page.md`.)

## For the owner, in plain words

The cases where a bigger start could have hurt were tried: a reader who stops for 15 seconds and then asks for a far frame, a server that
restarts mid-load, and a link whose buffer holds only 10 or 32 packets. The 240 000-byte start lost in none of them. The first picture stayed
about a fifth of a second sooner (from ~600 to ~400 ms on this cellular-like link), and the jump, the ask after the pause and the refill after a
restart came out the same or a little better. The pause does not resend a big burst, because our controller keeps its pace over an idle
spell. These are cloud-machine times, not a phone's. The word asked: **make 240 000 the initial window under `cubic-restart`?**
