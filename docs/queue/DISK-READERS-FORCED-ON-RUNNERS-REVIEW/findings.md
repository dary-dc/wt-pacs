# DISK-READERS-FORCED-ON-RUNNERS-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/disk-readers-runners` `9b56c6ddd`, draft PR 942 into
`claude/disk-readers`, against its brief and `docs/disk-access/evidence/asked-frame-readers.md` §Protocol
(`461b927e0`). Recomputed with scripts of this review's own, not `summary.py`: [`recompute.py`](recompute.py) (left-out
rule, medians, use, every contrast with its A/A resolution) and [`aa.py`](aa.py) (each A/A per round). Rows:
`lab/disk-readers/rows/2026-12-25-runners/sessions-1-16/<runner>/rows.tsv`, 84 a host.

## Checked, holds

* **Page before the first counted run.** The protocol is `461b927e0` (2026-12-22 21:53 UTC); the counted run 51859140962
  ran on `834a3c208` (2026-12-25 22:42 UTC), whose only change from `461b927e0` outside rows and docs is the new
  workflow (`git diff --stat`). The `SESSIONS="1 16"` subset departs from "as written"; it is said, with its reason
  (the as-written run 51844029745, its rows kept) and its fix row queued.
* **The workflow** (`.github/workflows/disk-readers-runners.yml`): push to its own branch only, `contents: read`, no
  secret, actions pinned by commit, no existing workflow changed: §CI machines met.
* **Rows are what the page says.** 84 rows a host, 6 rounds × 2 counts × 7 arms; none left out by the protocol's rule
  (every row miss share 1.00, rings 0 on pool arms and one a session on ring arms, `named` within slots). Arms
  interleaved in `order.py`'s seeded order, a different order each round, the same on both hosts.
* **Every number of the dated Results recomputes**: the CPU-a-frame medians (x64 453–457 µs at `s1`, 361–367 at `s16`;
  arm64 537–571, 480–488), the ring-against-pool CPU medians (x64 −1.3 to +0.2 %, arm64 −4.2 to −0.6 %), the use
  (medians 0.50–0.62 at `s1`; every `s16` row 0.91–0.97 on both sides, both hosts, so `SATURATED` is right), the
  `s1` p50 A/A (A1 2.23 against A1aa 2.85 ms), the thread medians quoted. Every contrast is a tie in my recomputation,
  as in `summary.txt`, under both p90 readings below.
* **The A/As' spread against every contrast judged** (CPU a frame, `s1` and `s16`; wait at `s1`): no contrast's median
  passes its resolution. The nearest: arm64 `s1` ring against pool, one slot, CPU −4.2 %, signs 6/6, against 4.5 %
  (`summary.py`) or 6.5 % (nearest-rank p90, the largest of six); x64 `s16` ring four against one, CPU +1.1 % against
  1.3 % / 1.6 %, signs 5/6. Both stay ties. No A/A drifts past its own spread on CPU (medians −0.3 to +1.0 %); the
  x64 `s1` p50 A/A is wide (per round −38 to +77 %), so that cell resolves nothing, as the page says.
* Claims stay inside the fixtures (forced misses, loopback, 164 kB frames, one core a side, 1 and 16 sessions); no
  wait judged at 16; nothing about a device. No arm below its best: every arm took its path in every row.

## Blocker

**B1. The threads bullet reads medians of a two-mode distribution, and one of its claims is false on the rows.**
Per row `threads_peak` at `s16` (both hosts): the ring arms never pass 4 in any of 36 rows. The pool arms are two-mode:
x64 A3 `4 55 5 53 50 8`, so the quoted "A3 6 → 29 peak" is a median no row had; x64 A1 `4 7 3 18 15 10`, A1aa
`3 15 7 15 19 5`. On arm64 the page says "only pool·4 rises (4.5 → 7), the one-slot pool arms stay at 3–4", but
A1 reached 18, A1aa 17 twice, A2 18: 4 of the 18 one-slot pool rows at 16 sessions held 17–18 threads. Against the A/A,
the pool's own copy differs per round by −83 to +467 % on threads at arm64 `s16` (A1aa ÷ A1), so a pool-arm thread
median at six rounds separates nothing between pool arms; what the rows do show cleanly is ring ≤ 4 in every row
against pool up to 18 (one slot) and 55 (four slots) at 16 sessions. The verdict's direction holds and is stronger than
written ("fewer on x64 at 16 sessions" is true on arm64 too, by the rows' maxima); the bullet and the verdict line
misstate the rows. A Results claim the rows contradict is not a wording minor: fix row
DISK-READERS-RUNNERS-THREADS-FIX.

## Minors (for the file's gathering row)

* **m1.** `summary.py`'s "p90" of six A/A ratios takes the 5th of 6 (`round(0.9·5)` = 4, half to even); nearest-rank
  p90 is the 6th. No verdict here changes under either; the page's §The rule should name which (a clause), as more
  rounds or a closer contrast would make it matter.
* **m2.** "Cells took 32–36 s a host past a ~100 s build" reads as each cell; it is all 84 cells together
  (`timing.txt`: `cells 32 s`, `cells 36 s`), and the plan's "~20 min" guess was off by far: say "the 84 cells took".
* **n1.** The line doc's trim also dropped "by construction" from the shelved element-playback bullet (to stay under
  12 288 B; now 12 271 B on the branch): outside the row, harmless.

Line-doc size step on the branch (which already contains `claude/disk-readers` `ac7319f44`): every line doc within
12 288 B. `scripts/comment_budget.sh` ok. The rest of the gate not run here: the change is a workflow, rows and docs;
CI's gate does not run on PRs into `claude/disk-readers`.

Not merged (the row says so). After B1's fix and its review: ready to merge `claude/disk-readers-runners` into
`claude/disk-readers`.
