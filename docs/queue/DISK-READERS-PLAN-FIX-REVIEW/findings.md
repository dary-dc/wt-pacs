# DISK-READERS-PLAN-FIX-REVIEW: findings

Blind review of PR 648, `claude/disk-readers` at `ead8c7e55` (fix commits `06d147443`, `ba408e6ef`, `23f870592`,
`ead8c7e55` over the reviewed `b178be614`), against `docs/queue/DISK-READERS-PLAN-REVIEW/findings.md` and the brief,
2026-12-22. The reviewer wrote none of it. Nothing was timed.

**Verdict: B1, M1–M5 and m1–m3 are closed as the findings file states them; nothing outside them changed. One new
major (M6), two minors (m4, m5).** Fix rows appended: DISK-READERS-PLAN-FIX-2, DISK-READERS-PLAN-FIX-2-REVIEW.
M6 touches only the past-RAM fill line: the forced-misses run (no fill cells) can start from `ead8c7e55`.

## Rerun here (one 4-vCPU cloud container, `RWF_NOWAIT` honoured, io_uring allowed)

* `cargo test -p series-server --features lab-levers -- forced_misses ask_slots force_misses lab_lever`: 7 passed.
  The whole `series-server` suite, default and `lab-levers`: 172 and 181 passed, 4 ignored each.
* Mutants, redone:
  * `onto` dropping `ask_slots` (M5's): the new `lab_lever_ask_slots_reaches_the_sessions` fails. **Killed.**
  * `Sessions` handing the pipeline `TILE_SLOTS`, not its `ask_slots`: every test passes, as no test spans `Sessions`
    to the reader. `run.sh --quick` at 1 session on that mutant (untimed): `LEFT OUT s1 A1|A1aa|A2|A4 r1: named 4 past
    1 slots`. **Caught at run time**, by M5's second half, as the finding asked.
* `summary.py`: `synthetic.py b1|m1|m2|m5` regenerated; rows, old and new outputs byte-identical to the fix's files.
  Each fix reverted alone, on its own case:
  * B1, A2 floored: 12 rows left out, 12 contrasts "too few rounds". Killed.
  * B1, fills floored: 24 rows left out. Killed.
  * B1, A2 gated on its cell's A1 dropped: **no case fails** (m4). By hand, `b1` with `s1 A1 r1` at half misses:
    `LEFT OUT s1 A1 r1: miss share 0.50` and `LEFT OUT s1 A2 r1: its cell's A1 row was not cold`. The code holds.
  * M1, the pool's A/A read from the ring's: all 36 contrasts "too few rounds". Killed.
  * M1, the smaller of two paths' resolutions taken: **no case fails** (m4); `max` read correct.
  * M2, threshold never reached: wait contrasts judged at the saturated count. Killed.
  * M5, the `named` check dropped: no row left out. Killed.
* `run.sh --plan`, both regimes: forced 6 rounds, asks 256 at 1 session, 32 after; past RAM 6 rounds, asks 256 then
  16, a ~103 GiB series on this container's 16 GiB of RAM; the past-RAM line on a machine in use printed.
* Gate: `--quick --brief` stops at its prerequisites (no WASM client built). By hand: comment budget ok, line docs
  within 12 288 bytes, links 3 unresolved (the same 3 as on `claude/release-v0`), no personal path, the lab bench
  builds, `run.sh` parses. Log: `gate-steps.log`.

## Each finding

* **B1** closed: `COLD_FLOOR_ARMS` excludes `A2` and fills; an `A2` row needs its cell's floor-passing `A1`; miss
  share is a column; a prediction-4 line reads the fill. Page states the rule. *But see M6.*
* **M1** closed: `A1aa` added to arms, levers and page; `AA` per path; a crossing contrast takes the larger; on a host
  with no ring the pool contrasts are judged (`m1` case: 18 judged, the 18 crossing ones "too few rounds").
* **M2** closed: server use = CPU a frame × frames ÷ wall ÷ pinned cores (`asks` is the pass's total, so × sessions is
  in it); the client's from `schedstat` over its own threads, on stderr so other scripts' columns stay as they were
  (no other script reads `server_ab`'s stderr as rows). Rule on the page.
* **M3** closed: `asks_at` gives ≥ 256 waits a cell; 6 rounds in both regimes; the budget recomputed from `SUM_ASKED`.
* **M4** closed: the NVMe threads ~64 by Little's law; the 840 MB/s row's read size stated as unnamed, not 164 kB.
* **M5** closed: test killed its mutant; `named` peak taken into the row and checked (fills exempt, rightly: a fill
  names 2).
* **m1** closed (outcome 1 phrased on the 2 × 2's four contrasts); **m2** closed (the wording, the simpler option);
  **m3** closed (budget line and page).

## New

**M6. Prediction 4 is refuted by construction.** A past-RAM fill session reads 16 frames (`ASKS`). Its first frame is
read pooled before any advice (`FillReader::read`, the `_` arm), and the second is started pooled before `advise` runs,
both on a region the 4 MiB gap keeps cold, so each session opens with 1 to 2 misses: a miss share of **6.3–12.5 % at
every count (D)**, against the prediction's ≤ 1.1 %. The 0.7–1.1 % (ADR §2) is a long walk's steady state, where those
opening misses vanish. The summary would print `REFUTED` at every count and point the window question at a defect that
is not there. The fix's own `b1` case shows it: `fill1 miss share 6.25% REFUTED`. *Fix, simplest first:* (a) say on
the page that 16-frame fills cannot test the 1.1 % and print the miss share without a verdict; or (b) judge it on misses
past each session's opening, `(misses − 2·sessions) ÷ (reads − 2·sessions)`, with the assumption labelled (D).
Longer fills cost tens of GiB more series and are not proposed.

**m4.** Two of the fix's rules have no synthetic case that fails without them: `A2`'s gate on its cell's `A1` and the
larger of two resolutions. Add a `b1warm` case (one `A1` row half warm) and one where the ring's A/A is wider than the
pool's on a crossing contrast.

**m5.** The forced `--plan` prints "a fill's 32", though the forced regime runs no fill. Print it past RAM only.

## Each arm's advocate

* **A1, pool·1; A1aa.** At its best, and now judged on its own path's noise. 256 waits at 1 session.
* **A2, pool·1 with names advised.** At its best: kept past RAM wherever its cell is cold, its hits shown as a column.
* **A3, pool·4; A4, ring·1; A5, A5aa.** Unchanged by the fix and at their best; A5 no longer sets every resolution.
* **The fill.** Today's on every arm, judged against a bar its 16-frame sessions cannot meet (M6).
* **The two questions.** Still apart: the 2 × 2 unchanged; outcome 1 now reads all four of its contrasts.

## Fixtures and limits

One 4-vCPU cloud container; code read, tests and synthetic rows; the one `--quick` run on a mutant is behaviour, not
time. M6's miss share is derived from the reader's code and the protocol's 16 frames, not measured.

## In plain words

The fix does what the review asked, and each part was checked by breaking it. One thing is left. The check on
read-ahead for the fill expects almost no misses, but each short test session always misses its first one or two
frames. So it would report a problem that is not there. That needs a small fix before the run that fills a disk. The
quick run that forces misses can go ahead now.
