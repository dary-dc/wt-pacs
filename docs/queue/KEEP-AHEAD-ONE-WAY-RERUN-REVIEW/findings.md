# The one-way K's re-run, reviewed blind

`claude/keep-ahead-depth` at `eb3780dff` (draft PR 656 into `claude/release-v0`), page
`docs/client/evidence/keep-ahead-depth.md` §9.2 and §9.2.1. The reviewer wrote none of it.

## 1 · The page before the rows (M)

§9.2 at `42e39aa23`: pushed 20:12:10 UTC (the branch's push events), the smoke at 20:16:13, the first counted visit
20:16:18 (the first row's `t`). Between `42e39aa23` and `eb3780dff` nothing under `lab/keep-ahead-depth/` but rows and
their summary changed: the rig, the patches and `summary.py` are as pre-registered. `9ad1fe0a3` (`CONGESTION=`) adds
the flag to both servers and records it per row, nothing else.

## 2 · The rows are what §9.2 says (M, `recompute.py`)

128 rows, rounds 31 to 38, 16 arm-cells of 8, one series `dbts_b1-q8-g8`, `congestion: cubic-restart` in all 128,
none void, relay self-timing p99 at most 0.87 ms. The order is four Williams orders over N, N2, K2C, K2O, each used twice,
the same order across a round's four cells, as §9's run (rounds 21 to 28) used. SIL17 rows all carry the blackout,
no other cell does. JUMPMOVE has 13 steps in every row.

## 3 · The summary recomputed (M)

`recompute.py` reads the waits from `steps` (summed for SCROLL and SIL17, the last step for the jumps) and the bytes
from `arrivals`, without `summary.py`. Every median, difference and floor in §9.2.1's table agrees:
SCROLL N 2 930, N2 2 926, K2C 1 905 (−1 026), K2O 2 130 (−800), floor 30; SIL17 1 400, 1 348, 1 358, 1 326, floor 53;
JUMP 554, 554, 633 (+78), 554 (−0); JUMPMOVE 553, 550, 633 (+80), 550 (−2), floor 30. No jump at 900 ms or more.
The distributions do not lean on the median: all eight K2C JUMP visits (625 to 637 ms) lie above all eight of N's
(548 to 562); K2O's (546 to 570) overlap N's. The relay's overflow: at most 815 in a session, medians 365.5 to 367.5 by arm.
By §1's rule K2O passes and K2C fails, as the page says.

## 4 · The fix under every arm (M, D)

`run.mjs` starts one pair of servers, from `BASE`, for all four arms; the trees differ in the client only. So
`--congestion cubic-restart` reached every arm by construction, and each row records it. `55da266aa` and `42e39aa23`
have no `client/` or `server/` difference, so N's tree is the K arms' base. On `55da266aa`, `stop-arm.patch`,
`cap-arm.patch`, `one-way-arm.patch`, `no-stop-arm.patch` apply in turn and leave no `stopFrames` call in
`client/transport/`. Removing the stop follows STOP-KEEP-REACH's DROP, which its review upheld and its fix row is
applying in the product now.

## 5 · Is K2O below its best?

No. On JUMP its want is N's and it now carries nothing else: it ties N (−0). On JUMPMOVE it ties N too (−2), so the
stop it no longer has could not have made it better. On SCROLL its 800 ms gain sits 225 ms behind K2C's, the price of
starting the keep after two steps (§9's definition). Its SIL17 gain (−75) is inside the 100 ms the rule asks of a
removed wait; the pass rests on SCROLL alone, which the page says.

## 6 · Smaller (no verdict moves)

* **n1.** "3.7 MB more than N on the jump made while moving" (§9.2.1 *Its scope*, §8's plain words): the medians are
  19.045 and 15.253 MB, 3.8 MB, as `one-way-rerun-summary.txt` gives. Replacement: "3.8 MB more ... (19.0 against 15.3)".
* **n2.** "the median 366 in every arm": 365.5 to 367.5. Replacement: "the median about 366 in every arm".
* `docs/lines/client.md` says "its blind review is next": stale after this row; the next row on the branch updates it
  (a review pushes no branch, as the earlier review did).

## 7 · Checks

Comment budget ok; personal paths none; lab absent ok; links: the base's 3, no new one. `gate.sh --quick` stops at the
WASM prerequisite (log `gate.log` here); no `client/` or `server/` file changed, so no test to mutate. No CI check runs
on `eb3780dff`.

## 8 · Verdict

Ready to merge: claude/keep-ahead-depth, eb3780dff (not merged). No blocker; n1, n2 with replacement text above, no
fix row (two roundings).

Fixtures: one series `dbts_b1-q8-g8`, one lossless relay link (20 Mbit/s, 40 ms, 170-packet queue), one 4-vCPU
container, headless Chromium, software decode; no phone, no random loss; the recomputation ran in a cloud container on
the committed rows.
