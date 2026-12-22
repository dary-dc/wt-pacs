# Where a return to a seen frame waits

Written 2026-12-22 by the session that runs it, before any visit of §3 (the commit that adds this page is cited in §4).
Labels: **T** theory (read in the code), **D** derived, **M** measured.

## 1 · The decision and its outcomes

*Found* (`claude/keep-ahead-depth:docs/client/evidence/keep-ahead-depth.md` §6, M): on the product's viewer,
`dbts_b1-q8-g8`, 20 Mbit/s and 40 ms, after frames 1 to 30 at 100 ms a step, a return to frame 3 waits 888 ms (median
of 8) under today's default (*nearby*, K = 0) against 544 to 558 ms with any keep part, though frame 3's coded bytes are
in the device's cache in every arm. *Decides:* whether the default's return wait has a cause the client can remove.

* **A client cause** (the decoders, the queue, the cache, the paint): the smallest change that removes it, behind a test
  that fails without it, mutated; proposed if §3's rule holds.
* **A host cause** (software AV1 on three cores, decoding frames ahead while the return decodes): this page says so,
  nothing is changed.
* **The link** (frame 3 fetched again): a cache defect, its fix as the first outcome.

## 2 · Where the 0.9 s can go (T, read at `claude/release-v0` `524e57ed0`)

Frame 3 is in group 0 (frames 0 to 7, key 0), so its paint needs frames 0 to 3 decoded in one decoder's chain. The
return's want (`controller.js` `wantOrder`) puts 3, then 0 to 7, then the held groups; its decode part is group 0 and
one more. `downloader.js` `serveKept` reads 0 to 7 from the cache, the first four at ask priority, and `pump` gives
keyframe 0 to a decoder `decoderFor` finds free.

* **H1, a decoder held by a group ahead.** `holdsAGroup` keeps a decoder whose next frame has a record from any
  keyframe. Under K = 0 the decode part ahead of frame 30 (group 4, frames 32 on) is still on the wire when the reader turns
  back, link-bound (§6 there: N waited at 16 to 18 on SIL), and the return's want owes nothing on the wire, so
  `serveWant` neither ends that run nor asks anything: up to `cfg.decoders` decoders can each hold a group whose
  next frame arrives at the link's pace, about 0.19 s a frame at 20 Mbit/s (0.46 MB a frame, D). Under a keep part
  the series has arrived by then and every decoder is free.
* **H2, the cores.** Frames of groups ahead, arriving, decode beside frames 0 to 3 on the same three cores, so each
  of 0 to 3 decodes slower.
* **H3, the cache's read.** OPFS reads of 0 to 3 wait (a write queue, `quiet()`).
* **H4, a fetch again.** Frame 0 to 3's bytes are not in the cache and cross the link.
* **H5, the paint.**

## 3 · Protocol

**Rig** `lab/return-seen-wait/run.mjs`: `claude/keep-ahead-depth:lab/keep-ahead-depth/run.mjs` (§4 there) unchanged in its link, relay,
series, pinning and cell RETURN, with one more tree, **D** = `claude/release-v0` with `stamps.patch` (a lab call that
returns, for every frame the view took, the downloader's stamps: ask, cache read, last byte, dispatch, decoder,
decode start and end, and the view's take), read 1 s after the return is shown. **DW** is D under *wider*.

**Diagnosis** (not a verdict, so not interleaved with a fix): RETURN, arms N, D, DW, 6 rounds in `lab/order.mjs`'s
order. For each D and DW visit the return's wait is split at frame 0's dispatch, frame 3's decode end and the paint:
*before dispatch* = frame 0's dispatch − the step; *decode* = frame 3's decode end − frame 0's dispatch; *paint* =
the rest. Read beside it: which decoders held which frames at the step, and frames 0 to 3's cache-read and last-byte
stamps.

**Predictions** (T): H1 if D's *before dispatch* has a median of 200 ms or more and DW's under 50 ms, with frame 0's
decoder last on a frame of a later group; H2 if *decode* is 150 ms or more longer in D than in DW with *before
dispatch* under 50 ms in both; H3 if frame 0's cache read − its ask is over 100 ms; H4 if any of 0 to 3 has a
last-byte stamp after the step; H5 if *paint* differs by more than 100 ms. D's return wait is expected within N's
noise of N (the patch adds one array push a frame).

**A fix**, if a client cause is found: arms N, N2 and F (the fix's tree) on the five cells of the keep-ahead page,
`lab/order.mjs`'s order, 8 rounds, pre-registered in a dated section here before its first counted visit. *Rule*
(the row's brief): proposed if RETURN's median falls by more than N2's gap to N, and no cell's median worsens beyond
its N2 gap.

**Fixtures and limits**: one series, `dbts_b1-q8-g8` (50 frames, groups of 8, a memory window of 15); one link, a
userspace relay on its own core; this 4-core cloud container, the browsers on three, headless Chromium decoding AV1 in
software; no phone, no radio.

## 4 · Diagnosis (M, 2026-12-22, rounds 1 to 6)

Page pushed at `0f3f0baf4` before the smoke (round 0, `rows/smoke.jsonl`, not counted); rows
`lab/return-seen-wait/rows/diag.jsonl`, 18 visits, none void or failed; split by `split.py` into `rows/diag-split.txt`.
Medians of 6, ms:

| arm | return wait | before dispatch | decode (0 to 3) | paint |
| --- | --- | --- | --- | --- |
| N | 462 | | | |
| D (N, stamped) | 689 | 36 | 591 | 50 |
| DW (*wider*, stamped) | 485 | 30 | 405 | 50 |

* **H1 refuted**: frame 0 is dispatched 13 to 55 ms after the step in every visit; no decoder holds it back.
* **H3, H4, H5 refuted**: frame 0's cache read 9 to 37 ms; none of 0 to 3 crossed the link; the paint 30 to 94 ms (*corrected 2026-12-22*: was 28)
  in both arms.
* **H2 found, with its client cause**: the return's wait is four serial decodes (frames 0 to 3, one chain). In DW
  two decoders work through it, group 0 and the decode part's second group (8 to 15), at 104 to 191 ms a frame. In D
  the old run's group 4 (frames 31 to 35) is still landing, outside the return's want, and the third decoder decodes
  it beside them: three decoders on the browsers' three cores, and frames 0 to 3 take 218 to 377 ms each in the three
  visits where group 4 decoded through the whole return (rounds 3, 4, 6: waits 993, 777, 909; 830 to 915 ms of
  old-run decode in the window). In the other three it decoded less: rounds 1 and 5 one frame each (139 and 79 ms of
  overlap, waits 601 and 509), round 2 three frames, 31 to 33, in 429 ms of its 559 ms return (*corrected 2026-12-22*:
  this line said "one frame or none" for all three, which round 2 refutes; the finding stands, the split is less
  clean). No DW visit has an old-run frame decoding in the window.
* N's median here, 462 ms (one visit of 6 over 600), is below the keep-ahead page's 888: this container's three
  cores are not that run's; the slow mode is the same (D, 4 of 6 over 600).

**The change** (`client/transport/downloader.js` `waitsForWant`, at `278ec340b`): a fill frame the want's decode part
has left waits for a decoder while a frame of the decode part is with one; an ask never waits. The frame is still
decoded and kept afterwards, as before. Test `aLeftFrameWaitsForTheWant` fails on the parent and on three mutants
(no wait; no `decoded` mark; asks wait too).

## 5 · The change against today's, pre-registered 2026-12-22 before its first counted visit

**Arms** N, N2 (`claude/release-v0` `524e57ed0`, this branch's parent) and **F** (`278ec340b`); the five cells of
the keep-ahead page (SCROLL, SIL17, SIL30, JUMP, RETURN) as written in `run.mjs`; `lab/order.mjs`'s order; rounds 1
to 8 (round 0 a smoke, not counted). Rows `lab/return-seen-wait/rows/fix.jsonl`.

**Predictions** (T):

* **RETURN**: F removes the third decoder's work from the return, so F's median falls to the two-decoder time (DW's
  485 ms here, ±50) and its slow mode (over 600 ms) all but goes. Against N the fall exceeds N2's gap only if N is in
  its slow mode in a third of its visits or more; here it was 1 of 6, so **a tie is as likely as a win** on this
  container. *Refuted* if F's median is above N's by more than the noise.
* **JUMP**: the old run's frames landing after the jump also wait, so F's jump is **as fast as N's or faster**.
  *Refuted* if F is later by more than the noise.
* **SCROLL, SIL17, SIL30**: frames landing behind a reader moving one way are few; **a tie**. The risk: a waiting
  group keeps its decoder from a keyframe of the want (`holdsAGroup`), which would show as F later on SCROLL.
* **Bytes**: the change moves no byte: equal.

**Rule** (the brief): F is proposed if RETURN's median falls by more than N2's gap to N, and no cell's median worsens
beyond its N2 gap (the noise floor: the larger of 30 ms and that gap).

## 6 · Results (M, 2026-12-22, rounds 1 to 8)

Run from `c68934fb1` (§5 pushed before round 0, the smoke, `rows/fix-smoke.jsonl`, not counted); trees `524e57ed0`
(N, N2) and `278ec340b` (F); rows `lab/return-seen-wait/rows/fix.jsonl`, 120 visits, 119 kept (one N2 RETURN void by
the relay's self-timing, none failed); `rows/fix-summary.txt` by `summary.py`. Medians of 8, ms; noise the larger of
30 and N2's gap to N.

| cell | N | N2 | F | F − N | noise | prediction (§5) |
| --- | --- | --- | --- | --- | --- | --- |
| SCROLL | 2 920 | 2 956 | 2 959 | +38 | 35 | a tie: **met** in size (F − N2 +3), **past the noise by 3 ms** |
| SIL17 | 1 663 | 1 658 | 1 648 | −15 | 30 | a tie: **met** |
| SIL30 | 1 990 | 2 138 | 2 329 | **+338** | 148 | a tie: **refuted by the median** (below) |
| JUMP | 554 | 1 070 | 548 | −6 | 517 | as fast or faster: **met** (N2's slow-mode jumps make the noise wide) |
| RETURN | 554 | 510 | **476** | **−78** | 44 | DW's time ±50 and no slow mode: **met** (0 of 8 over 600 ms; N 2 of 8, N2 0 of 7) |

Bytes equal but RETURN's (N 18.7, F 16.8 MB: F's last visit closed before the old run's tail landed; the change moves
no ask).

**SIL30 is bimodal in every arm** (M): the silence's wait falls at step 17, about 0.7 s, or at step 15, about 1.4 s,
and the median of 8 sits on the edge between them: the slow mode in N 2 of 8, N2 3 of 8, F 4 of 8 (Fisher two-sided,
N against F, p = 0.61). Not diagnosed here: that what sends the silence to step 15 is the same in all three arms is *theory* (*corrected
2026-12-22*: this line stated it unlabelled; no SIL30 visit was stamped, and §5's predicted risk would show there).

**By the rule** (§5): RETURN falls beyond the noise (−78 against 44), but SIL30's median is worse beyond its noise
(+338 against 148) and SCROLL's by 3 ms past it: **not proposed**. The return's slow mode is the one this page found,
and the change removes it on this container (0 of 8); but here N met it in 2 of 8 visits, so the median gain is small,
and the rule's medians of 8 cannot tell a bimodal cell's mode count from a change.

## 7 · Verdict, with its scope

* **The cause** (M, §4): a return to a seen frame waits on four serial decodes; under K = 0 the old run's frames,
  landing outside the want, decode on the third decoder beside them and about double each decode on three cores. A
  client cause, not the link and not the cache; the cores are the host's, the work is the client's choice.
* **The change** (`278ec340b`): removes that slow mode on the return (F 0 of 8, N 2 of 8) and costs no jump; **not
  proposed by the brief's rule**, which SIL30's mode count fails (4 of 8 against 2, p 0.61) and SCROLL's +38 fails by 3
  ms. What would decide it: SIL30 and RETURN re-run under a protocol that counts modes (pre-registered, by a session
  that did not run this one). *Run 2026-12-22, §8 to §10: it did not decide it either; not proposed. Decided by §11's
  rank test, §12: proposed.*
* **Scope:** one series (`dbts_b1-q8-g8`, groups of 8, a memory window of 15), one link (20 Mbit/s, 40 ms, a
  userspace relay), this 4-core container with the browsers on three and AV1 in software, headless Chromium; no
  phone. A host with more cores than decoders, or decoding in hardware, would see less of the contention; a phone's
  cores are slower. The keep-ahead page's 888 ms was another container's: here N's median was 462 to 554.

## 8 · The deciding run, by slow-mode counts: pre-registered 2026-12-22 before its first counted visit

Written by a session that ran none of §4 to §6, from their rows. §6 shows SCROLL, SIL30 and RETURN bimodal in every
arm, so a median of 8 says which mode it landed on, not what the change does. This run counts the modes instead.

**Arms** N, N2 (`524e57ed0`) and F (`278ec340b`), as §5; **cells** SCROLL, SIL30, RETURN as written in `run.mjs`;
`lab/order.mjs`'s order; rounds 1 to 16 (round 0 a smoke, `rows/modes-smoke.jsonl`, not counted); rows
`lab/return-seen-wait/rows/modes.jsonl`; counted by `modes.py`, pushed with this section. Rig and fixtures as §3.

**Slow modes**, fixed from §6's 119 rows before this run (*derived*; on them SIL30's and SCROLL's lines each split the
arms' visits with no visit between the modes; RETURN's does not: *corrected 2026-12-22*, this line said so of all three,
but RETURN's 600 ms sits 1 ms under N's 601 ms visit, the next below it 578, so RETURN is not cleanly bimodal on §6's
rows either):

* **RETURN**: the return's wait over 600 ms (§4's slow mode; §6: N 2 of 8, N2 0 of 7, F 0 of 8).
* **SIL30**: the longest step is step 15 (the silence's wait at about 1.4 s rather than step 17's 0.7 s; §6: N 2,
  N2 3, F 4 of 8). N2's round 1, its longest at step 16 (1 082 ms), is not counted slow, as §6 did not.
* **SCROLL**: any step over 300 ms (§6: N 2, N2 2, F 3 of 8; fast visits' longest step is under 300 ms, slow ones' 549
  to 1 027 ms). Not the brief's "over 3.3 s" in total: N's round 8 has two steps over 700 ms and a total of 3 217 ms,
  so that threshold would call a stalled visit fast; on §6's rows any total over 3.1 s gives the same split as this.

**Rule** (stated before the run; N and N2 are the same tree, so their gap is the noise and their sum the control):

* **RETURN falls** when F's count is below both N's and N2's and Fisher's exact test, one-sided, F's visits against N's
  and N2's pooled, gives p < 0.05.
* **SCROLL or SIL30 rises** when F's count exceeds the larger of N's and N2's by more than their gap and the same test,
  one-sided the other way, gives p < 0.10 (the looser bar on the side of the change's risk).
* **F is proposed** if RETURN falls and neither SCROLL nor SIL30 rises; otherwise not proposed, with the counts.

**Predictions** (T): RETURN, F 0 to 1 slow of 16 against N and N2 together at about a quarter (§6, 2 of 15), which
passes the test only if the control meets its slow mode in 8 of 32 or more (at F 0 of 16, p = 0.028); **a fall too
small to pass is as likely as a pass** on this container. SIL30 and SCROLL: a tie, unless §5's risk (a waiting group
keeps its decoder from a keyframe of the want, `holdsAGroup`) is real, which would show as F's SIL30 or SCROLL count
above both controls'.

**If F's SIL30 or SCROLL count is above both N's and N2's** (whether or not it passes the rule): 4 stamped visits of
F on that cell (arm FS, `stamps.patch` applied to F's tree, `FIXSTAMPS=` in `run.mjs`), not counted, rows
`rows/modes-stamped.jsonl`, to read whether a decoder sat on a waiting frame while a keyframe of the want waited for
one. A cause found there appends its fix row.

## 9 · Results of §8 (M, 2026-12-22, rounds 1 to 16)

Run from `142934590` (§8 and `modes.py` pushed at `b6a222e89`, its SCROLL range at `142934590`, before round 0, the
smoke, `rows/modes-smoke.jsonl`, not counted); trees `524e57ed0` (N, N2) and `278ec340b` (F); rows `lab/return-seen-wait/rows/modes.jsonl`, 144 visits,
144 kept (none void, none failed); `rows/modes-summary.txt` by `modes.py`. Every round holds all nine units in
`lab/order.mjs`'s order. Slow visits of 16 per arm:

| cell | N | N2 | F | bound (§8) | Fisher one-sided p, F against N + N2 | moves |
| --- | --- | --- | --- | --- | --- | --- |
| SCROLL (a step over 300 ms) | 9 | 5 | 8 | rises above 13 | 0.458 | no |
| SIL30 (longest at step 15) | 8 | 5 | 8 | rises above 11 | 0.378 | no |
| RETURN (over 600 ms) | 9 | 6 | **4** | falls below 6 | **0.125** | **no** |

**By the rule** (§8): RETURN's count falls below both controls' (4 against 9 and 6) but not by the test (p 0.125
against 0.05); neither SIL30 nor SCROLL rises: **not proposed**. F's SIL30 and SCROLL counts are not above both
controls', so §8's stamped visits were not run.

* **The risk §5 named is not seen** (M): F meets SIL30's and SCROLL's slow modes as often as N does (8 of 16 each),
  and N2, the same tree as N, fewer (5). §6's SIL30 lean (F 4 of 8 against N 2) was the spread two copies of one tree
  show here. On this run the modes are clean: SCROLL's slow visits have a step of 390 to 1 094 ms, its fast ones none
  over 170; SIL30's silence ends at step 15 (1.28 to 1.44 s) or 17 (0.69 to 0.79 s), three visits at step 16 (1.03 to
  1.07 s, one per arm, not counted slow).
* **The return's gain is in the direction §4 predicts and not shown** (M): F's returns 427 to 681 ms against N's 414
  to 844 and N2's 418 to 809; medians 522 against 611 and 595. This container is slower than §6's (SCROLL's fast
  visits about 3.0 to 3.2 s here, 2.9 there), and RETURN is not bimodal on it: N's waits run evenly from 414 to 844, so
  §8's 600 ms line, fixed from §6's rows, cuts through F's own tail (4 visits at 606 to 681) rather than between two
  modes. The test's power was the risk §8's predictions named; the control's rate (15 of 32) was higher than predicted
  and F's (4 of 16) too.
* *Not the rule, for the reader* (D, read after the run): §5's median rule on these rows would propose F (RETURN −90
  against a noise of 30; SCROLL −120 and SIL30 −19, both under their noise); and §6's and §9's RETURN counts pooled,
  F 4 of 24 against N and N2's 17 of 47, give p 0.074. Neither was pre-registered for this run; neither decides it.

## 10 · Verdict of the two runs, with its scope

* **Not proposed** by either pre-registered rule (§5 on medians, §8 on mode counts). *Superseded 2026-12-22 by §12:
  proposed by §11's rank test.* The change costs nothing that
  either run could see (SCROLL, SIL17, SIL30, JUMP: no worsening beyond the gap between two copies of today's tree),
  and both runs lean the return its way (§6: 0 of 8 slow against 2 of 15; §9: 4 of 16 against 15 of 32), but neither
  shows the return's gain past its pre-registered bar on this container.
* **What it would take**: a host where the return's slow mode separates (one with fewer cores per decoder, or a phone),
  or a measure that does not depend on a slow line drawn on another container: the time of the old run's frames on a
  decoder during the return (§4's split), which the change removes by construction. Neither is run here.
* **Scope**: as §7: one series (`dbts_b1-q8-g8`), one link (20 Mbit/s, 40 ms, a userspace relay), a 4-core cloud
  container with the browsers on three and AV1 decoded in software, headless Chromium; §9's container is not §6's.
  No phone.

## 11 · The deciding run, by ranks: pre-registered 2026-12-22 before its first counted visit

Written by the session that runs it, which ran none of §4 to §9, from the review of §8 to §10
(`claude/work-ledger:docs/queue/RETURN-SEEN-WAIT-FIX-REVIEW/findings.md` §4). §9 shows RETURN's waits continuous on
this container, so a slow line drawn elsewhere discards most of the signal; this run compares the waits by rank.
SCROLL and SIL30 showed no rise in two runs (§6, §9) and are not run again; JUMP, the other one-step cell, is the guard.

**Arms** N, N2 (`524e57ed0`) and F (`278ec340b`), as §5; **cells** RETURN and JUMP as written in `run.mjs`;
`lab/order.mjs`'s order; rounds 1 to 32 (round 0 a smoke, `rows/ranks-smoke.jsonl`, not counted); rows
`lab/return-seen-wait/rows/ranks.jsonl`; computed by `ranks.py`, pushed with this section. The wait of a visit is its
last step (the return, or the jump). Rig and fixtures as §3.

**The test**: a one-sided Mann-Whitney rank-sum test, mid-ranks for ties, its p by permutation (200 000 relabelings,
seed 1, p = (hits + 1) / (draws + 1)); the effect is P(first faster) = 1 − U / (n₁ n₂).

**Rule** (stated before the run; N and N2 are the same tree, so they are pooled as the control and their mutual test
is the noise):

* **RETURN falls** when F's 32 returns rank below N's and N2's 64 pooled at p < 0.05.
* **JUMP rises** when N's and N2's 64 jumps pooled rank below F's 32 at p < 0.10 (the looser bar on the side of the
  change's risk).
* **F is proposed** if RETURN falls and JUMP does not rise; otherwise not proposed.
* N against N2, both ways and on both cells, is reported as the noise; it changes nothing in the rule.

**Predictions** (D, from §9's rows resampled, the review's §4): power about 0.87 for RETURN at 32 against 64, P(F
faster) near 0.66 if §9's effect holds. JUMP (§6): a tie, F as fast as N or faster (§5); N2's jumps met a slow mode
near 1.1 s in 6 of 8 visits there against N's 3, so the control's jumps may spread wide. *Refuted* if RETURN's P(F
faster) is 0.5 or less, or JUMP rises.

**What each outcome leads to**: F proposed, the branch is ready to merge at its tip with the change; not proposed,
`278ec340b`'s change and its test are reverted on the branch by a revert commit and the evidence merges alone.

## 12 · Results of §11 and the verdict (M, 2026-12-22, rounds 1 to 32)

Run from `d87c6ca7d` (§11 and `ranks.py` pushed at `39f4b0a3c`, before round 0, the smoke, `rows/ranks-smoke.jsonl`,
not counted); trees `524e57ed0` (N, N2) and `278ec340b` (F); rows `lab/return-seen-wait/rows/ranks.jsonl`, 192 visits,
**171 kept, 21 void** by the relay's self-timing (its p99 over 1 ms: RETURN N 3, N2 5, F 4; JUMP N 4, N2 2, F 3), none
failed; `rows/ranks-summary.txt` by `ranks.py`. This container's relay voided far more than §6's or §9's (1 of 264),
spread over every arm; the rule counts kept visits only, so each arm has 27 to 30, not §11's 32.

| cell | N | N2 | F | test | P(first faster) | one-sided p | moves |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RETURN, median (range), ms | 610 (395 to 961) | 581 (437 to 1 081) | **528.5** (423 to 887) | F faster than N + N2 | 0.642 | **0.0166** | **falls** |
| JUMP, median (range), ms | 951 (546 to 1 161) | 595 (529 to 1 208) | 572 (532 to 1 156) | N + N2 faster than F | 0.394 | 0.946 | no |

Noise, N against N2 (same tree): RETURN P(N faster) 0.524, p 0.38 one way and 0.62 the other; JUMP 0.418, p 0.86 and
0.14.

**By the rule** (§11): RETURN falls (p 0.017 against 0.05) and JUMP does not rise: **F is proposed.**

* **The predictions** (§11): P(F faster) 0.64 against §9's 0.66, as predicted; JUMP a tie, F's median the lowest of
  three. JUMP is bimodal in every arm, a fast mode near 0.55 s and a slow one near 1.0 to 1.2 s (N 15 of 28 slow, N2
  12 of 30, F 10 of 29, *derived* with a 900 ms line read after the run); not diagnosed here, and not this change's: it
  is as common in today's tree.
* *Not the rule, for the reader* (D, read after the run): the 21 void visits counted too give RETURN P(F faster) 0.661,
  p 0.005, and JUMP p 0.93; the verdict does not hang on the voids.
* **What changes on the branch**: nothing; `278ec340b` stays, and the branch is ready for its review.

**Verdict of the three runs, with its scope.** §5's medians and §8's mode counts could not tell the change from noise
on a return whose waits are continuous on this container; §11's rank test, pre-registered with twice the visits, shows
F's returns faster than today's (P 0.64, p 0.017) with no cost on the jump, and §6 and §9 showed none on SCROLL, SIL17
or SIL30. **Proposed** for the return under *nearby*. Scope as §7: one series (`dbts_b1-q8-g8`), one link (20 Mbit/s,
40 ms, a userspace relay), a 4-core cloud container with the browsers on three and AV1 in software (§12's container
is neither §6's nor §9's, and its relay voided 11 %), headless Chromium; no phone. A host with more cores than
decoders would gain less; the size of the gain on a phone is not measured.

