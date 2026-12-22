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
  that did not run this one).
* **Scope:** one series (`dbts_b1-q8-g8`, groups of 8, a memory window of 15), one link (20 Mbit/s, 40 ms, a
  userspace relay), this 4-core container with the browsers on three and AV1 in software, headless Chromium; no
  phone. A host with more cores than decoders, or decoding in hardware, would see less of the contention; a phone's
  cores are slower. The keep-ahead page's 888 ms was another container's: here N's median was 462 to 554.
