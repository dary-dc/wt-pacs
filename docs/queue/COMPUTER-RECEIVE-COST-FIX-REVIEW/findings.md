# COMPUTER-RECEIVE-COST-FIX-REVIEW: findings (2026-12-26)

Blind review of `claude/computer-receive-cost` at `6faa7cbba` (draft PR 922, into `claude/release-v0`, mergeable clean). This
session wrote none of the work: the fix's `by:` is another session, and so is the first review's. Read against the fix's
brief (`docs/queue-measure-2026-12-22.md` §COMPUTER-RECEIVE-COST-FIX), the page
`docs/native/evidence/computer-receive-cost.md`, `docs/queue/COMPUTER-RECEIVE-COST-REVIEW/findings.md` and §Reviews.

## What holds

* **The addendum came before the counted run.** §3's addendum is `4911eb3c2` (committed 06:19:07 UTC). It is an ancestor
  of `8e7988e95`, the commit run 51908358469 measured; the run was created 06:19:43 and its first fill ended 06:22:45
  (the rows' `at`). After `4911eb3c2`, §1 to §4 and the addendum are unchanged: the page's later hunks are all in §5.1's
  correction note, §5.4, §6 and §7. The workflow's `paths` filter skips docs-only pushes, which is why there is no run at
  `4911eb3c2` itself.
* **Every arm's server is at its default.** In all 126 rerun rows, `server_flags` is empty except Linux's `quinn-ack10`
  (`--peer-ack-every 10`) and the loss cells' `--congestion cubic-restart`. `8e7988e95` changes only the workflow's
  matrix (Linux and macOS) and `run.py`'s arm (`quinn-ack2` becomes `quinn-ack10`, and the flag moves to that arm),
  plus a stall column in the summary.
* **The rows recompute.** `recompute.py` here was written by this session and does not use `run.py`'s summary. Run on
  `lab/recv-cost/rows/*-8e7988e95-*` and `*-1ea78a882-*`, it gives every figure in §5.4 to the printed digit: medians,
  ranges, client and server cores, the paired ratios with their "n of 7", the `loop-32k` ceilings and the loss cells' times
  and ratios. It finds 126 fills and 100 800 of 100 800 frames exact, with no error row. The macOS quinn arms' server cores
  run 0.86–1.20 across every fill, the server's 1.91× sends to Chrome (Linux `loop-250k`) hold, and so does "client and
  server about 2 of 3 cores".
* **The stalls by arm and rate.** The rule is a fill under a third of its arm's median in that cell. At the server's
  default it finds 0 of 56 loopback quinn fills: Linux `quinn-ack2` 14 and the rerun's `quinn` 14, macOS `quinn` and
  `quinn-apple` 28. At one ACK in 10 it finds 7 of 56: 12-25 Linux `loop-250k` round 4 and `loop-32k` round 2, macOS
  `quinn` rounds 2 and 6 (`round` as the rows number it), and the rerun's `quinn-ack10` `loop-250k` round 3 and
  `loop-32k` rounds 1 and 5. Chrome has none. The one-sided Fisher p of 0.0064 recomputes. Under the brief's rule, the
  first review's seven slow fills are four in the 12-25 rows: the page's correction is right.
* **The verdict stays inside its fixtures.** I read §4's rule ("the quinn arm's ceiling is not server-bound below it")
  as the page does. Its own metric line says a bound ceiling "claims a lower bound on the client". A lower bound of 143
  or 152 clears 1.05 × 99 = 104, so the client's own ceiling clears it too. The binding works against quinn, so the
  reading is conservative. Chrome's arm meets §4's conditions for a client ceiling: server 0.76 of a core at the median,
  client tree 1.24 of 3. The fix brief's "not server-bound" restates §4 ("That is the page's §4 rule unchanged"). It
  adds no stricter condition. §6's scope keeps it to loopback on one 3-core cloud runner, with a floor, not a Mac on a
  real network. `docs/native/design.md` Open 7 moves by one line that says the same.
* **Nothing else changed.** The fix's six commits touch only the page, the workflow, `run.py`, the two row files,
  `docs/native/design.md` and `docs/lines/native.md`. The merge `030393e1a` takes `claude/release-v0` (`2c2fc1849`, still
  its tip). The server diff against the release is the one the first review read. Windows is not rerun, as the brief
  allows.
* **Gate.** CI's gate at `6faa7cbba` (run 51916253626) is green: product, lab, native, deploy and parts. `claude/release-v0`
  is already in the branch, so the merged tree is the tip. On it, every line doc is under 12 288 bytes and the comment
  budget is ok. `check_links.py` has 3 unresolved, all in files this PR does not touch (`docs/av1/queue.md`,
  `docs/cloud-queue.md`).

## Blockers

None.

## Minor (for the gathering row)

* m1: §7 says "the erratic Mac numbers came from a test setting". §5.4 says the tie is by association and the cause is
  not separated. The plain words should say the stalls went away with the setting off.
* m2: §5.1 says the server sent "1.00× for Chrome on Linux at 32 KB". That holds for the median only. In both runs,
  3 of 7 Chrome `loop-32k` fills on Linux lost thousands of packets (12-25: 14 833, 8 338, 2 188; 12-26: 15 472, 13 110,
  4 446). One macOS `loop-250k` fill in the rerun lost 10 011 (about 1.07×). Both are the overrun that
  RECEIVER-OVERRUN-SENDS already measures, so no new action is needed. The sentence should give the per-fill range.
* m3: the Fisher test treats 112 fills from two systems, two cells and two runs as one sample. The page labels it
  *derived*. It could also say the fills are not independent draws.

## Ends

Ready to merge: `claude/computer-receive-cost`, `6faa7cbba`.
