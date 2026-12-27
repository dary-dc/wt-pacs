# CUBIC-QUEUE-CAP-REWORK-REVIEW: findings

Blind review (this session wrote none of the page, the protocol, the build, the run or the rework) of
`docs/transport/cubic-on-a-deep-queue.md` §7 on `claude/cubic-queue-cap` at `22ef91cb6`, against the brief of
CUBIC-QUEUE-CAP-REWORK and its plan. Read 2026-12-27.

Fixtures: the trial's raw rows `lab/cubic-queue-cap/rows-{viewer,long}-2026-12-27.jsonl` (relay, ≤ 30 Mbit/s, no phone, one
Chromium build); the round model `docs/transport/cubic-on-a-deep-queue.py` (`shared()`: one flow against one Cubic, fluid tail
drop, no pacing, no acknowledgement delay; it ranks, it does not size). The reviewer's own scripts beside this file:
`sizes.py` and `letgo_sizes.py` (the drain lines read with no code from `drain_misses.py`; output `sizes.out`), `seeds.py`
(the model's NB500 over 24 seeds; output `seeds.out`). Packets per drain are the logged rate × the least / 1452, as
`drain_misses.py` takes them (derived: the logged rate is the filter after the verdict, so it is the drain's size, not
the packets actually sent).

## Rerun, the refuted cells first

* **NB500 (P2), the model.** `python3 -I cubic-on-a-deep-queue.py` reproduces `cubic-on-a-deep-queue.out` byte for byte.
  The six-seed figures of §7's table recomputed: A 34.9–42.7 %, `cubic` 41.8–55.9 %; A ≥ 10 points under in five seeds,
  over 10 in three — as written. Over 24 seeds (`seeds.out`, model): `cubic` median 47.8 (38.1–63.2), built 40.6
  (23.4–47.6), A 35.0 (28.3–45.2). **A loses NB500 in the model, robustly**; the "none" for A holds.
* **R1D (P1), B.** Read against `server/src/transport/bdp_cap.rs`: a missed first read clears the filter to that round's
  own sample (`self.rates.clear(); self.rates.extend(sample)`), so the second read is sized from a round's rate, as §7
  says; B cannot size it smaller from the last hold round's rate (a hold round at g × BDP delivers at least the drain
  round's rate). The 16 second misses stand; **the "none" for B holds** (theory, as labelled).
* **The miss counts.** Every count in §7's "What the misses are" recomputed from the rows by `sizes.py` and equal: K1 30
  of 43 under 16 packets, 0 of 12 at 16–32, 7.0–8.0 ms; R1D 40 of 68 under 32, 27 at 6.8–15.6 ms, 13 at 19.0–129.7, 0 of 5
  at 32 or more; R2I 34 of 36 under 32, 6.9–15.0; WIFI-HELD 2.2–4.4; CELL-LONG 0 of 168, WIFI-LONG 0 of 169. K1 1.27–1.30 ×
  and NB20 1.27–1.71 × recomputed. The BDPs (8.8 and 24.4 packets) and the jumps (R1D 2963/1721 = 1.72 ×, R2D 1198/772 =
  1.55 ×, `summary-viewer-2026-12-27.txt`) recomputed.
* **The quoted source.** google/quiche at `211fce416` fetched: the three quoted lines and the constant are verbatim
  (`quiche_protocol_flags_list.h` 259, 264; `quic_received_packet_manager.cc` 382; `quic_constants.h` 311).

## Blocker

**B1. The acknowledgement-delay account does not fit the sizes of most of the reads it is said to explain, and the owner
is told it as the cause.** §7: "a read round of fewer packets than the receiver acknowledges at once has only delayed
acknowledgements" — the receiver's count is 10 (`quic_max_retransmittable_packets_before_ack, 10`). §7's bins split at 8,
16 and 32, never at 10. Split at 10 (`sizes.out`, M): R2I's 34 misses are all on drains of 16–32 packets (none under 16);
WIFI-HELD 11 misses at 10–16 and 22 at 16–32 (none under 10); K1 8 of 17 at 10–16 miss. Of the let-gos §7 counts as
including "a read of that size" (`letgo_sizes.py`, M): R2I 16 of 16 and WIFI-HELD 10 of 10 have both reads on drains of
10 packets or more; K1 4 of 14; R1D 7 of the 14 (their only such read on a drain of 10 or more). "Of that size (at most 1.45 × the least)" counts by the read's excess,
not by the drain's size. The account can still fit if those rounds sent fewer packets than their cap (application-
limited after R2I's pause, say), which the drain line does not record: untested. Yet the plain words say it as fact
("most of the check's false alarms were never about the line's speed: the browser deliberately waits…") and so does
`design.md`'s line ("a drain round's read misses on the client's quarter-round acknowledgement delay").
*Does it move the verdict?* No: A is decided by NB500 (above), B by R1D's reset-sized second reads, and the wider-margin
leg of "no third change" by measured ratios. The denser-read leg rests on the 10-packet account; with reads of 16–32
packets missing too, a denser read is not shown to help either, so "none" stands on weaker but different ground.
*Fix:* doc only, CUBIC-QUEUE-CAP-REWORK-FIX.

## Minors

* **m1.** The model's B sizes from the last round's rate only the first drain round (`phase == 1`); the read round
  (`phase == 2`) keeps the filter's top. On NB500 both sit at the 4-packet floor, so the row is unchanged, but §7 should
  say what the model's B is.
* **m2.** The `quic_ack_decimation_delay` description is cut mid-sentence without a mark (it goes on "…, this fraction can
  be overridden by connection option AKD3."); and the 10-packet flag "Has no effect … after an ACK_FREQUENCY frame is
  received": the obvious third change, the server's `peer_ack_every` (`server/src/transport/tuning.rs`), is closed by
  `docs/CLIENTS.md`'s measured "Chromium 141 does not advertise `min_ack_delay`"; §7's "no third change" should cite it.
* **m3.** "10 points or more under it in five seeds of six" pairs seeds across rules, but the model's draws diverge once
  the windows differ, so seeds are not paired; a median and range over more seeds is the reading (`seeds.out`).

## Scope and checks

Nothing outside the brief changed (`git diff 38ae504112 22ef91cb6b`: §7, the model, its output, `drain_misses.py` and its
output, `design.md`'s one line, the line doc). `drain_misses.py` reproduces its committed output. Comment budget ok; the
transport line doc 12 286 bytes on the branch (≤ 12 288). Gate: `scripts/gate.sh --quick --no-browser` stops at its
prerequisite step on the missing WASM client build (no WASM tool in this container, `gate.log`); CI not read.
