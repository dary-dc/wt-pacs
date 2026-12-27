state: done
started: 2026-12-27 05:25 UTC
heartbeat: 2026-12-27 05:30 UTC
by: hhLsDMjr
outputs: findings on claude/work-ledger docs/queue/CUBIC-QUEUE-CAP-REWORK-REVIEW/; claude/cubic-queue-cap 653d0e691 (line doc); PR 1045 draft, not merged; fix rows appended

## Plan

Reviews CUBIC-QUEUE-CAP-REWORK's §7 of `docs/transport/cubic-on-a-deep-queue.md` at `claude/cubic-queue-cap` 22ef91cb6, blind (this session wrote none of it).
Decides: whether "none" stands, or fix rows. Simplest first:
(1) the refuted cells first: NB500 rerun by the reviewer's own call of the round model (`shared()`), each share and seed against §7's table; R1D, K1, R2I miss counts and let-go reads recomputed from the raw rows by a script of the reviewer's own, not `drain_misses.py`'s output;
(2) the quoted QUICHE lines checked against their source; the theory/derived/measured labels read;
(3) A's and B's verdict logic read against §1's rule as built (the reset, the 4-packet floor, the alarm);
(4) nothing outside the brief changed (the diff from 38ae504112), comment budget, line-doc size, links.
Checked by: each number of §7 recomputed or marked not recomputed. Ends "ready to merge: branch, commit" or fix rows. Findings in `docs/queue/CUBIC-QUEUE-CAP-REWORK-REVIEW/findings.md`.

## Resume

2026-12-27 05:30 UTC: findings pushed (B1 doc-only, m1-m3); next: append CUBIC-QUEUE-CAP-REWORK-FIX and its review to the queue file, then done
2026-12-27 05:25 UTC: claimed. Next: the brief.

## Result

Fix rows: one blocker (B1), doc only; the verdict "none" holds. Read: `cubic-on-a-deep-queue.md` §7 on `claude/cubic-queue-cap` at 22ef91cb6 (PR 1045, draft, not merged); line doc at 653d0e691; findings `docs/queue/CUBIC-QUEUE-CAP-REWORK-REVIEW/findings.md`.
Fixtures: the trial's raw rows (relay, ≤ 30 Mbit/s, no phone) read by the reviewer's own `sizes.py`, `letgo_sizes.py`; the round model (one flow against one Cubic, fluid, no ack delay; ranks, does not size) rerun, output identical, and over 24 seeds by `seeds.py`.
Held (recomputed): every miss count, ratio, BDP and jump in §7; the quiche lines verbatim at `211fce416`; A loses NB500 in the model over 24 seeds (median 35.0 % against cubic-restart's 47.8 %, built 40.6); B leaves R1D's reset-sized second reads as built (`bdp_cap.rs`).
B1 (M): the account "a read round of fewer packets than the receiver acknowledges at once" (10) does not fit most reads it is given for: R2I's 34 misses are all on drains of 16–32 packets, WIFI-HELD's on 10–32, K1's 8 of 17 at 10–16 miss; of the let-gos said to include such a read, R2I 16/16, WIFI-HELD 10/10, K1 4/14, R1D 7/14 have it only on drains of 10 or more. Untested reading: application-limited rounds. The plain words and design.md's line state the cause as fact.
m1 the model's B sizes only the first drain round; m2 the cut quiche quote, and ACK_FREQUENCY closed by `docs/CLIENTS.md` (Chromium 141 advertises no `min_ack_delay`) not cited; m3 seeds are not paired across rules.
Appended: CUBIC-QUEUE-CAP-REWORK-FIX (after CUBIC-QUEUE-CAP-RUN-FIX, same branch) and its review.
Gate: `--quick --no-browser` stops at the missing WASM client build (no WASM tool here); comment budget ok; line doc 12 288 bytes (limit). CI not read.
For the owner: the rework's conclusion is right: neither repair saves the queue fix, and the release keeps today's controller. What is not right yet is the reason given for the check's false alarms: the browser's delayed acknowledgement explains the small checks, but most false alarms happened on checks large enough that the browser should have acknowledged at once, so their cause is still unknown. The page will say so before it is merged.
