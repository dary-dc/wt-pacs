# RESTART-AFTER-IDLE-FIX-REVIEW: findings

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of PR 1113 (`claude/restart-after-idle`
at `f506af5c27`, draft, into `claude/release-v0`). Reviewed against the brief, its plan options and
`docs/transport/evidence/restart-after-idle.md` on the branch. Labels: **read**, **derived**, **measured**, **theory**.
2027-01-01, by the review's session.

## What was done

1. **§4 recomputed** from `lab/restart-after-idle/rows/v3` (rows and raw relay logs) with a reader of my own,
   [`read.py`](read.py), which finds the restart differently (the longest silence in the 3 s before the gesture, the
   gesture placed on the relay's clock from the row's `pageAt` and `gesturesAt`). Output: [`v3-recount.out`](v3-recount.out).
   **Every count of §4's table matches** (overflow in 400 ms 21/48 against 0/48; a drop in 2 s 32/48 against 7/48; late
   14/48 against 15/48; p50s; the 8 slow fix visits, 332–377 packets in 400 ms, stops 2024–2088 ms). The restart both
   readers find lies 571–647 ms before the gesture's estimate in every visit: one silence of 2.9–3.2 s, the same one.
2. **The rerun** (**measured**, 02:52–03:46 UTC): the branch's `run.sh` unchanged, rounds 12–19 (fresh seeds, so r40
   only), FLICK r40 at 0 % and 3 % loss up, D and DS, the trees interleaved and alternated by round; the parent
   `claude/list-a-stream-each` at `65bd28db8d`, the fix the same tree with `f506af5c27`'s `loss_bound.rs` (as the fix
   row ran it). 64 visits, none errored. Rows, raw relay logs, run log: [`rows/`](rows/); read: [`read.out`](read.out).
3. **Mutants redone** on the branch, `cargo test -p series-server --lib loss_bound` (13 tests): [`mutants.sh`](mutants.sh),
   [`mutants.out`](mutants.out).
4. CI on PR 1113 read; the diff's scope read.

*Fixtures and limits:* the fix row's (its evidence §1): one relay in a 4-core cloud container, r40 (20 Mbit/s each way,
20 ms one way, 170-packet queue), `dbts_b1`'s 50 frame sizes padded (2.08–2.20 MB), `bbr-bound` with
`--initial-window-bytes 240000 --shallow-send-buffer`, Chromium headless; 8 visits a cell in the rerun. Container times
are quoted only between the trees interleaved on it. c725 was not rerun (the fix row's 6 rounds stand unchecked).

## Rerun, r40 FLICK, 8 rounds (**measured**)

| | overflow in the 400 ms after the restart | a drop in the 2 s | stop over 1590 ms | over 2000 ms |
| --- | --- | --- | --- | --- |
| D 0 %, parent / fix | 1/8 / 0/8 | 3/8 / 0/8 | 2/8 / 1/8 | 0 / 1 |
| D 3 % | 3/8 / **2/8** | 4/8 / 2/8 | 2/8 / 3/8 | 0 / 1 |
| DS 0 % | 5/8 / 0/8 | 8/8 / 4/8 | 4/8 / 3/8 | 0 / 0 |
| DS 3 % | 6/8 / 0/8 | 8/8 / 0/8 | 5/8 / 1/8 | 0 / 1 |
| pooled | 15/32 / **2/32** | 23/32 / 6/32 | 13/32 / 8/32 | 0 / 3 |

Pooled with the fix row's run (**derived**): overflow in 400 ms 36/80 parent, 2/80 fix; late 27/80 parent, 23/80 fix;
D alone late 8/40 parent, 10/40 fix. Neither run separates the trees on late stops.

## Findings

**B1 — "the overflow after the idle is gone (0 of 48)" does not replicate.** Two fix visits of the rerun overflowed
inside the 400 ms, both D 3 %: round 12 queued 284 packets in the first 100 ms (the line drains ~170) and dropped from
119 ms, 359 drops in the 400 ms; round 17 queued 305 packets between 100 and 200 ms and dropped from 174 ms
(**measured**, `rows/raw/FLICK-r40-3-{12,17}-D-m-fix`). *Derived:* a first flight over the line's rate means the window
at the restart was over the rate's cap, which under this design is BBR's window as the floor (cap 3), or the restart
not taken; the logs do not say which. The evidence's §4 bullet, §5 ("in every visit") and the owner paragraph
("stopped the overflow completely") are to be corrected in place: fewer (2 of 80 against 36 of 80), not gone. **The
fix row's verdict — not ready, not adopted — holds and is, if anything, stronger.**

**B2 — CI is red on PR 1113.** `gate (product)` fails at `scripts/check_personal_paths.sh` on `lab/restart-after-idle/run.sh`
lines 4, 6, 13 (`/home/user/...`), **read** from the job's log (run 53077724835). The row's Result said CI's run was owed;
it is red for a reason the branch owns, not the base.

**m1 — the restart's cap outlives the restart.** **Read:** after `restart`, `growth_linear` stays set until a lossy round,
so a clean connection regrows one packet a round for the rest of the session, and every later idle takes the smaller of
the old cap and the new (`h.min(hi)`). This is the mechanism of the slow visits (8/48, and 3/32 in the rerun, 364–365
packets in 400 ms, stops 2038–2078 ms): BBR's restart (the draft's §4.3.4.4, quoted in the evidence) paces one return
to the target and leaves the window as is; this cap stays. *Theory:* on r40 at ~100 ms rounds the cap regains ~10
packets a second.

**m2 — three behaviours no test pins** (mutants survive, `mutants.out`): M9, a smaller cap held before the idle replaced
by the restart's (`h.min(hi)` → `hi`); M10, the idle timed from the last empty batch, not the first; M12, the BDP floor
dropped (with BBR's window as a floor the `max(self.bdp())` term binds only when BBR's window is under one BDP and
srtt < 1.25 min RTT, so it is likely removable: the simpler form). The eight mutants the fix row names (M1–M8) and M11,
my own, all fail a test.

**m3 — the tree measured is not the PR's tree.** The fix was timed on `claude/list-a-stream-each` with its file, as the
rig needs the list; PR 1113 is on `claude/release-v0`, whose default carrier is today's asks, and the brief's own "Seen"
names today's asks overflowing too (TS 3 of 9). Today's asks were not measured with the fix. A scope line in §5.

Nothing outside the brief changed (`loss_bound.rs`, `lab/restart-after-idle/`, the evidence file, one line of
`docs/transport/design.md`, one row of `docs/lines/transport.md`).

## Verdict

The fix's verdict **holds** (not ready, not merged); its headline claim does not (B1), and its CI is red (B2). The
problem it was to fix stands — the first flight after a pause overflows r40's queue in 36 of 80 parent visits — and the
fix row appended no next row, so this review appends **RESTART-AFTER-IDLE-FIX-2** and its review (§Rules: a problem
found gets its action the same day).

## For the owner, in plain words

I checked the "restart after a pause" fix by re-running its test myself on new random seeds. The earlier numbers add up
exactly. But one claim does not survive: the fix was said to stop the link's buffer overflowing after a pause every
time, and in my run it still overflowed twice in 32 visits, because when the connection's own estimate is large the fix
lets the whole burst go. The fix's conclusion — do not merge it — stands. Its automatic check also fails, because a lab
script names folders of the machine it ran on.

The underlying problem is real (the buffer overflows after a pause in almost half the visits without the fix), so I
queued a second attempt: hold the slower restart for one round trip only, as the congestion-control specification does,
instead of for the rest of the connection. Nothing changes for readers until one passes.
