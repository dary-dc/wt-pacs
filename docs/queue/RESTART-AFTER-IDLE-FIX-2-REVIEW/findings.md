# RESTART-AFTER-IDLE-FIX-2-REVIEW: findings

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of PR 1113 (`claude/restart-after-idle` at
`795ae3e815`, draft, into `claude/release-v0`) nor of either earlier review. Read against RESTART-AFTER-IDLE-FIX-2's
brief, plan and Result, and the branch's `docs/transport/evidence/restart-after-idle.md` §6. Labels: **read**,
**derived**, **measured**, **theory**. 2027-01-01, by the review's session.

## What was done

1. **Recount** of `lab/restart-after-idle/rows/v4-one-round` and `v5-clean-peak` with a reader of my own,
   [`count.py`](count.py): the restart is the first datagram after the *longest* silence in the relay's down-queue log
   that 300 or more datagrams follow within 1 s (the branch's `read.py` takes the first silence over 1 s; the last
   review's took the longest in the 3 s before the gesture). Every silence found is the 3.05–3.16 s idle before the
   gesture. Output: [`recount.out`](recount.out). **Every count of the Result and §6 matches**: (1) overflow in 400 ms
   4/8 fix against 3/8 parent, (2) 2/8 against 4/8; late (stop over 1590 ms) 2/8 against 2/8 and 3/8 against 5/8; fix
   datagrams in the 400 ms 782–851 and 723–857, none under 535.
2. **Rerun of the code left on the branch, cap (2)** (**measured**, 04:59–06:36 UTC): the branch's `run.sh` unchanged,
   rounds 44–55 (12 fresh seeds), r40 FLICK at 0 % and 3 % loss up, D and DS, and c725 FLICK and JUMPS at 3 % for the
   first 3 rounds; parent `65bd28db8d`, fix the same tree with `795ae3e815`'s `loss_bound.rs`, the tree order alternated
   by round. 120 visits, none errored. Rows, raw logs (`raw.tgz`), run log: [`rows/`](rows/). Read by `count.py`
   ([`rerun.out`](rerun.out)) and by the branch's `read.py` ([`rerun-branch-read.out`](rerun-branch-read.out)): they
   agree on every r40 count.
3. **Mutants** redone on `795ae3e815`, `cargo test -p series-server --lib loss_bound` (15 tests): the branch's eleven
   and six of mine, [`mutants.sh`](mutants.sh), [`mutants.out`](mutants.out).
4. **CI read**: run 53089259210 on `795ae3e815`, gate (product, lab, native), deploy, parts, gate-passed all success.
   Diff scope read: `loss_bound.rs`, `lab/restart-after-idle/`, the evidence file, one line each of
   `docs/transport/design.md` and `docs/lines/transport.md`; nothing outside the brief.

*Fixtures and limits:* the fix row's (evidence §1): one relay in a 4-core cloud container, r40 (20 Mbit/s each way,
20 ms one way, 170-packet queue) and c725 (103 Mbit/s, 13 ms one way, 725 ms of queue), `dbts_b1`'s 50 frame sizes
padded (2.08–2.20 MB, built here by `series.mjs` and `pack-series`, 107 409 397 B), `bbr-bound --initial-window-bytes
240000 --shallow-send-buffer`, Chromium headless. 12 visits a cell on r40, 3 on c725. Container times are quoted only
between the trees interleaved on it; the host was not otherwise loaded during the run (the mutants ran after it).

## Rerun, cap (2) against its parent, 12 rounds (**measured**)

| r40 FLICK | overflow in the 400 ms after the restart | a drop in the 2 s | stop over 1590 ms | fix under 535 datagrams in 400 ms |
| --- | --- | --- | --- | --- |
| D 0 %, parent / fix | 1/12 / 2/12 | 4/12 / 4/12 | 3/12 / 2/12 | 0/12 |
| D 3 % | 3/12 / 7/12 | 7/12 / 7/12 | 4/12 / 2/12 | 0/12 |
| DS 0 % | 6/12 / 9/12 | 11/12 / 12/12 | 6/12 / 3/12 | 0/12 |
| DS 3 % | 10/12 / 8/12 | 12/12 / 12/12 | 1/12 / 9/12 | 0/12 |
| pooled | **20/48 / 26/48** | 34/48 / 35/48 | 14/48 / 16/48 | 0/48 |

c725 at 3 %, 3 rounds: stop p50 parent / fix FLICK D 419 / 423, DS 423 / 423, JUMPS D 415 / 417, DS 417 / 418 ms; no
overflow drop in the 2 s on either tree (**measured**, 3 visits a cell: unchanged within what 3 visits can show).

## Findings

No blocker. **FIX-2's verdict holds, and more firmly**: cap (2), the code left on the branch, does not keep the first
flight after the idle inside r40's queue (26 of 48 against the parent's 20 of 48 on fresh seeds); it is not slow (no
visit under 535 datagrams) and no later at the stop (16/48 against 14/48). The difference between the trees is inside
what 48 visits can separate (**derived**: pooled overflow 46/96, fix minus parent +6 of 48). One cell leans the other
way on the stop, DS 3 % late 9/12 fix against 1/12 parent, offset by the three others; not separable at 12 visits a cell.

**m1 — §6's row (2) "4/8 / 2/8" reads as a gain that does not replicate.** The 2-round screen's fewer overflows (2 of 8)
are not seen over 12 fresh rounds (26 of 48 against 20 of 48). The verdict already rejects (2), on the drop's timing;
the table would carry this rerun's row if the branch is kept as the record. Minor, doc only.

**m2 — the Result's "(2) … first drop 100–225 ms after the restart"**: for (2) the two overflows began at 146 and
225 ms (§6's table says so); 103 ms is (1)'s. Minor, wording.

**m3 — six mutants survive** (`mutants.out`, R1–R6): srtt never learned (every idle a restart); the idle judged against
min RTT, not srtt; the restart keeping the round's losses; the round's peak read before the batch's acks; the window's
floor dropped under the restart's cap; the restart resetting the clean peak. The eleven the branch names each fail a
test. Moot while nothing is merged; a later restart rule would pin these.

**m4 — read:** `clean_peak` only grows (a peak from a faster period is kept for the session) and `round_peak` is sampled
after each batch of acks, under the in-flight at send time. Neither is why the cap fails (the round ends after ~1 min
RTT, evidence §6, **derived**), so no action.

## Verdict

**Holds.** No restart held one round passes; PR 1113 is not ready and not to be merged. The problem it was for stands:
the first flight after a pause overflows r40's queue in 20 of 48 parent visits here (36 of 80 before). What is left is the
owner's: close PR 1113 unadopted, or ask for a bound that outlasts the restart (evidence §6's *What would decide it*,
theory), which none of these rows' options was.
