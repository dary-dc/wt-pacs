state: done
started: 2026-12-04 04:46 UTC
heartbeat: 2026-12-04 05:08 UTC
by: 8hn3n7C9
outputs: findings here (one blocker, B1; M1, M2; N1); raw rows in docs/queue/LOSSLESS-LOST-REVIEW/ (fifo-probe.part.mjs, mutate.sh, probes.txt); LOSSLESS-LOST-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md; claude/lossless-lost at e4a34b08e unchanged; nothing merged (Amendment 16: for the next release)
## Result
Read `claude/lossless-lost` `e4a34b08e` against `claude/release-2026-12-03` `1d02a7188`, by a session that wrote none of it.
**Verdict: one blocker (B1)**, so the fix loop: LOSSLESS-LOST-FIX, then LOSSLESS-LOST-FIX-REVIEW. M2's half (a lost connection
never brings the view back) holds; M1's half (the hand's slice first) holds for one far ask and breaks for several.

1. **B1, the hand's ask has no bound, so a fast scroll back puts the hand's slice last (*measured*, unit rig).** `#askExactAhead`
   now sends the ask for the slice under the hand before checking `#fetching`, so every step onto a dropped exact slice sends one,
   whatever is in flight. The exact series' downloader queues asks first in, first out (`client/transport/downloader.js`,
   `queue.ask.push`; "Asks come before fill frames"). `fifo-probe.part.mjs`: 24 frames, memory window 4, slices 2 to 7 asked
   lossless, walked to 20, then every step back to 2 shown at once, the fake exact series answering in order, one at a time.
   Branch: asks `7,6,5,4,3,2`, six in flight, the hand's slice served **sixth**. Parent: asks `7,2`, one in flight, served
   **second**. So the row's own goal (the slice under the hand first) gets worse once more than two dropped exact slices are passed,
   and the slices passed are decoded for nothing. Two documents the branch changed now say otherwise: `a-slice-asked-exact.md` §2
   ("it waits for at most the decode already started"; "the slices the reader has passed are never decoded for nothing") and the
   row's result ("at most it waits for one decode already running"). *Derived* cost on the phone, from that page's 70–144 ms a
   decode: five decodes ahead is 0.35–0.72 s before the hand's own, where the parent had at most one (0.07–0.14 s), so
   0.28–0.58 s more. Where the device lacks the
   exact bytes, add each passed slice's wire time, about 2 MB each (that page, *derived*), all sharing the link. A cine over such a
   run does the same, one ask a tick. Fix (theory, the smallest): the hand's ask goes out at once only while nothing but the
   one-at-a-time ask is in flight. Then the hand waits for at most that ask and its own, which is what the page says. The probe
   becomes a test.
2. **M2 of the earlier review is closed (*measured*, unit; *read*, real path).** `adv.mjs` D: the view is painted at the slice 0
   times after the loss (parent 2, red). E: slice 1 is asked and painted exact while 15's ask hangs (parent: 1 waits for 15). A, B,
   C and F pass on both. On the real path a failed re-dial rejects the ask `lost` (`downloader.js`: an ask's `live()` throws
   `DialError`, then `fail(index, reason, true)`), so the wait and its retry are reachable, not only the rig's.
3. **M1, an untested rule (*measured*).** Eight mutants of the new code (`mutate.sh`); seven killed. **Survived: a refused, not
   lost, second ask of a slice already shown exact made to wait** like a lost one. No test covers the README's "a refused ask
   ... of a slice already shown exact show its view, red, and the button". One test.
4. **M2, still no browser with the exact server stopped.** Neither the row nor this review ran it. LOSSLESS-STAYS-REVIEW's
   `probe.mjs` needs its synthetic 162 MB pair (`mkbig.py`, `demo-pair.sh`). Owed to the fix or its review.
5. **N1, the retry never ends while the reader stays.** With the server down for good, a slice under the hand is asked every
   `exactRetryMs` plus a dial deadline. That is about one dial every 1 to 6 s in the product (the row's figure, *derived*), with
   no back-off, a hidden page included. `adv.mjs` never exits on the branch for this reason (5 ms in the rig). This is the rule as
   written, so it is not a blocker. Say it in the README's line if it stays.
6. **What holds (*read*):** the label `waiting` offers no button (`losslessAskable`), clears the mark and claims no quality (the
   screen test's word check covers it); cine follows `waiting` as it follows `withheld`, and the clock does not wait on a slice not
   ready (`clock.js`: each tick paints the frame due); a first ask's loss, a refusal and a failed digest keep their old paths; the
   design row and the evidence's correction are dated and in place. The change is small and simpler than a second state machine.
7. **Gate**: `scripts/gate.sh --quick` on `e4a34b08e`: **GATE OK in 696 s** (the WASM client built and the decoder vendor and
   hasher fetched first). It skipped what this container lacks: numpy, pydicom, the ingest's build, fetched sets, nginx, a GL display
   (`gate-quick-tail.txt`). The skipped steps do not cover the changed files.

Fixtures and limits: unit rigs only, the branch's own (`walkRig`: 24 frames, memory window 4, groups of 1) and the earlier review's
`adv.mjs` (24 frames, window 4, groups of 1 and 8); fake exact series that hang, answer in order, or reject `lost`; one cloud
container, Node 22. No browser, no real lost connection, no phone, no real link. The phone times in B1 are the evidence page's
estimates, not measured.

**For the owner.** This change does two things. First, if the lossless connection drops while you go back to a slice you had seen
lossless, the viewer no longer shows its AV1 picture. It keeps the last picture, says *Not ready*, and asks again about once a
second until the connection is back. I checked that in the unit tests, and it holds. Second, it tries to make the slice under your
finger come first, even when a far slice's lossless picture is still downloading. That works for one far slice. But it sends a new
request for every lossless slice you scroll over, and the lossless downloader serves requests in the order they came. So after a fast
scroll back over six lossless slices, the one you stop on is served sixth; before this change it was second. On a phone that is
roughly 0.3 to 0.6 seconds more (estimated), and more over the network. The fix is small: let the slice under the
finger jump the line, but only when one request is already in flight. It needs a test that a refused request still shows the AV1
picture in red. Nothing is merged; this is for the next release.
## Resume
Done. The fix loop is LOSSLESS-LOST-FIX, then LOSSLESS-LOST-FIX-REVIEW (both in the queue file). The fix-review should run the
browser probe with the exact server stopped if the fix did not.
