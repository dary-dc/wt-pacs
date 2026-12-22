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

**Rig** `lab/return-seen-wait/run.mjs`: `lab/keep-ahead-depth/run.mjs` (§4 there) unchanged in its link, relay,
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
