state: done
started: 2026-12-10 22:19 UTC
heartbeat: 2026-12-10 22:24 UTC
by: 1cCGiBnN
outputs: findings here; docs/queue/KEEP-WHAT-ARRIVES-REVIEW/ (stray.ts and stray.txt, the session probe; mutant.diff and mutant.txt, the test's mutant); fix rows KEEP-WHAT-ARRIVES-FIX and -FIX-REVIEW appended to docs/queue-client-2026-12-09.md; docs/lines/client.md one entry; nothing built, no branch, no PR, nothing run against the host
## Resume
Done. Nothing to resume.

## Result

Blind review of `docs/queue/KEEP-WHAT-ARRIVES.md`, each claim against the code at `claude/release-v0` `95c78e0e9` (still the
branch's tip at 22:20 UTC). Fixtures and limits: code reading; `client/transport/downloader.test.mjs` run whole (node 22.23.5,
this container, no browser); one mutant of `landed`; one probe of `FrameSession.deliver` (`frame-session.ts` run under node's
`--experimental-transform-types` with a stub carrier). No link, no phone, no timing. Labels: **read**, **measured** (here),
**theory**, **derived**.

**B1 (blocker): a frame of the ended run landing after it is requested again is not dropped: it is taken as that request's
frame, and the request's own copy is the one dropped.** `FrameSession.deliver` routes by index to whatever owes it now, a
waiter or the current fill's `pending`, not by the stream it came on (**read**, `frame-session.ts` `deliver`). Probe
(**measured**, `KEEP-WHAT-ARRIVES-REVIEW/stray.txt`): run 0-9 issued, then run 1-3; the old run's copy of 1 lands → `new run:1`,
the new run's own copy then dropped; frame 5 asked, the old run's copy lands → `ask:5`, the ask's own copy dropped; frame 7,
owed by no one, dropped. In the downloader the stale copy then meets a `wire` record and is decoded and kept (`landed`). So:
* §1's table, row 4 ("landing after a new run is issued ... dropped before the downloader sees it") holds only for a frame the
  new run does not owe and no ask waits on. For a frame the new want still names, which is path 3's case, it is used.
* Row 3's drop ("dropped ... asked again") happens only to a stale frame landing between the ask's landing (`forgetEnded`)
  and its own re-request (`serveWant` re-asks it as soon as an ask slot frees, `askDepth` 4: the test's asks `9 ... 2, 1`).
  After that, the second crossing is already on the wire whichever copy is used.
* §3's "A dropped frame the new want still names is then read from the cache, never asked again" and "lands once instead of
  twice (path 3)" therefore hold only for frames landing inside that window; how many do is not measured. Keeping strays
  coded saves no crossing for a frame already re-requested, and nothing on the client cancels the re-request.
* The plain words ("any that arrive after it are thrown away unread, and if they are still needed they are downloaded
  again") need the same narrowing: some are used and their re-request's copy is the waste; the link cost is the same.

**m1: the cited test does not pin the drop.** §1 says *aLateFrameOfAnEndedRunIsStillWanted* "is the drop in the third row:
frame 1 ... is not delivered from that copy and reaches the consumer only by being asked again". The test asserts only that all
ten frames reach the consumer. A mutant that keeps the late frame (`mutant.diff`) passes the whole file; instrumented, the
original re-asks 1 (`asks 9,...,2,1`) and the mutant does not (`asks 9,...,2`) (**measured**, `mutant.txt`). The drop is real
(that instrumentation), the test's claim is not. §3's "the test above would then assert the read, not the re-ask": it asserts
neither today.

**n1**: "about 35 such jumps" mixes MiB and MB: 256 MiB = 268.4 MB, / 7.38 MB = 36.4, / 6.45 MB = 41.6 (**derived**): about 36-42.
**n2**: "kept ... decoded in the view's store until its budget lets it go": a frame outside the want arriving at a full store
is the first `#farthest` picks, so `hold` may evict it at once (**read**, `store.js` `hold`); its coded copy stays in the cache.
**n3**: "decoded last, after the want's frames (`serveKept`)" holds with a cache (always on in the viewer, `dial-link.js`
`cacheOf`); without one `serveKept` returns at once and the queue is in arrival order; and want frames past `take` rank with it.
**n4**: on demand, the first frame asked before the session opens rides the dial as a one-frame fill (`serveWant`'s `whole`),
not an ask; nothing is dropped by it.

**Confirmed (read, or measured where said)**: `setWant` replaces the order only; an ask's frame always reaches its waiter and is
decoded and kept, its coded copy cached after the decode (`keep`); a frame of the ended run landing before the jump's ask is
kept, no new run being issued while an ask is owed (`issueFill`'s gate, the ask's `release` finding `wanted` cleared); the
second copy dropped; the keep part's frames cached coded before the ask, dropped the same way after; the store's 256 MiB and
`#farthest` order; the cache's no eviction, OPFS unbounded, 256 MiB in memory then nothing (`cache.js`); `take`'s two
refusals; the whole test file green; every quoted document line verbatim (`cache-plan.md` §11, §11.1 path 3, §11.7;
`ask-order-during-fill.md` §Experiment 2; `what-a-scroll-ahead-asks.md`); WINDOW-REFETCH-DIAGNOSIS's files never name path 3
(searched); no document rejects keeping late frames (searched `docs/` on both branches); RANKED-DEEP-CAUSE's 14 and 16 frames,
6.45 and 7.38 MB, two frames 0.93 MB, nothing written twice in 100 visits (its Result; the ADR's later corrections narrow
"crosses" to Cubic, which is the arm KEEP-WHAT-ARRIVES cites). The exact series' client (a lossless press) is not in the
row's scope list: it only asks, never fills, so it has no ended run (**read**, `view-worker.js` `connectExact`).

**For the owner**: the row's picture is right in the main: frames you asked for are always kept, and what the server had
already sent when you jump is kept if it arrives before the frame you jumped to. One part is wrong in a way that matters for
the change it proposes. A stale frame that arrives late is thrown away only if it beats its own second request; once the
client has asked for it again, the late copy is simply used and the second copy is the one wasted. Either way the frame
crosses the link twice, so the cost is as described, but the proposed fix (keep late frames in the cache) only saves the
second download for frames that arrive inside that short gap, and how often that happens is not measured. A fix row corrects
the page before anything is built from it.
