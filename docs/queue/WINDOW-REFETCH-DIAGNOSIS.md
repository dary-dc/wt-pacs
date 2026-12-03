state: done
started: 2026-12-01 15:26 UTC
heartbeat: 2026-12-01 16:49 UTC
by: cu8XMTYt
outputs: claude/window-refetch-1130 3311fa791, draft PR 453 into claude/eval-release; probes and rows in docs/queue/WINDOW-REFETCH-DIAGNOSIS/
## Resume
Done. PR 453 waits for its review (RELEASE-FIXES-REVIEW's kind, or a row of its own) and a merge by the queue's rule.

## Findings (written before the PR)

Read at `claude/eval-release` `1fdb51eb`. The three in-tab findings of `docs/reviews-2026-11-27.md` §5 item 5
(`claude/reviews-2026-11-28`), each with its cause:

**1. A group in flight restarts at its keyframe when the want moves** (WINDOW-WHOLE-GROUPS-MEASURE-2 m1; LTE 1×
forward, frames 24-28, 32-36, 40-45 twice a pass). Two causes in `client/transport/downloader.js`:
* (a) `setWant` widened every miss to its whole group from the keyframe (`wholeGroups`). The `ack` command deletes a
  decoded frame's record, so when the reader enters a group still on the wire (16..19 here, 20..23 not yet), the want
  20..31 became 16..31, `serveWant` counted 16 unsent, ended the run and asked 16..19 again. **Measured** on the
  stand-in (`timed.mjs`, one frame per 74 ms, a fill ended by any message as `docs/WIRE.md` §An ask during a fill):
  16, 17, 18, 19 cross twice.
* (b) The re-sent keyframe went to the decoder whose chain stood at 22 (`holdsAGroup` sees a held group only when
  `d.next` has a record, and 22 had none yet), so 22 then failed by name, "frame 21 of its group did not decode", and
  23 after it (**measured**, the stand-in's log). The same error is MEASURE-2 m2's on the tip; it is (a)'s consequence.
* (c) With (a) fixed a third showed: the run's last frame arriving makes `arrived` → `serveWant` issue the next run,
  and `fillHandlers`' `onFrame` then issued it again; the second `stream_frames` ends the first on the server and its
  head crosses twice (24 here). Reached whenever the want moves while its head is still the run's next frame.
**Fixed** (small, in the downloader, not one of the paths the cache replaces; it removes the re-ask the cache would
otherwise serve from disk and re-decode): a group is widened to its keyframe unless a decoder takes it on from its
first wanted frame (`takenOn`: a decoder due it next, or its predecessor queued or decoding; a predecessor on the wire
does not count, an ask ending its run: the first rule, `orphaned`, failed the gate's browser dispatch rig on exactly
that); a run's end issues the next run only if arriving at its last frame did not.

**2. A two-frame rock refetches** (10 of 96 starts at W = 15, FIX-REVIEW r-m2). Cause: `controller.js`
`nearestGroups` keeps a wanted group by a one-frame rank margin, and a two-frame step moves two groups' distances
apart by up to four, so the set flips; the frames let go (`store.js` `#farthest`) are asked of the wire again.
This is `cache-plan.md` §11.1 path 1, which CACHE-BUILD-MINIMAL replaces (a let-go frame is read from the kept
coded bytes, not the wire): **handed over, not built.** The failing test: `window.test.mjs`'s rocking test with
pairs `[i, i + 2]` (FIX-REVIEW's count, 18|20 at W = 15: 48 frames in six steps). A margin of M would hold rocks M
wide at a backward-lead cost (FIX-2 derived that the margin moves the backward switch later); after the cache, a
rock costs a read and a group's re-decode, not the wire, so a margin is a latency question for after the release.

**3. The four backward waits at 31, 23, 15, 7** (MEASURE-3 o1, LTE 1× only). Not the client's asking: MEASURE-3's
rows show no extra bytes on those passes (18.7 MB, 40 frames, the stand-in's count) and 2 to 5 of the group's frames
arriving during each wait (`steps-3.jsonl`, the `pr` arms). A backward entry lands on a group's last frame, which
decodes only after the whole group has crossed; the group behind is wanted 7 steps ahead (~2.4 s at the rig's pace).
**Derived** from those rows: a group took ~2.6 to 4.7 s to cross on LTE (the lead plus the wait), ~6 to 11 Mbit/s,
where 50 Mbit/s would take 0.6 s. **Theory** (Mathis et al. 1997, the loss-limited rate MSS/RTT × 1.22/√p): at 0.1 %
loss and a 38 ms round trip, ~10 Mbit/s for a loss-based controller, which matches; CLEAN (no loss) does not wait.
At 4× the steps are slower and the lead covers it. So the link binds: the cure is bytes ahead of the decoded window
(`cache-plan.md` §11.7, *Bytes ahead of the window*) or the later link work, not a client fix. The failing check:
`backward.mjs` here (a group's wire longer than the lead: **measured** on the stand-in at 1fdb51eb, 300 ms a frame waits at 31, 23, 15, 7, 0.40 s each, 40 frames, no refetch; 74 ms does not wait; at 400 ms the parent hangs forward on a frame failed by name, cause 1(b)).
Not run in a browser here; the congestion controller is not identified (quinn's default), so the Mathis fit is
theory only.

## Result
**Done.** Of the three in-tab findings, one is fixed, two handed on with their causes (§Findings above).
1. **A group in flight restarted at its keyframe**: `downloader.js` widened every want back to its keyframe and the
   re-sent keyframe could steal the decoder mid-group (a frame then failed by name); and a run's end issued the next
   run twice. Fixed in **draft PR 453** into `claude/eval-release` (+16 −8), test first (fails at `1fdb51eb`), four
   mutants caught. **Measured**, interleaved ABBA on a timed stand-in (node, 50 frames, G = 8, W = 15, 74 ms a frame):
   reader at 300 or 100 ms a step, identical; at 50 ms (outrunning the wire) forward 57-58 → 34 frames, 11.4 → 0.7 s
   waited, 4 → 0 frames failed. No slowdown. Gate `--quick` OK at `3311fa791`; the full gate's Docker rebuild blocked
   by Docker Hub's 429 (no decoder touched). Not timed in a browser (no coded series here).
2. **The two-frame rock**: `nearestGroups`' one-frame margin; `cache-plan.md` §11.1 path 1, CACHE-BUILD-MINIMAL's.
3. **The backward waits at 31, 23, 15, 7**: the link's rate under 0.1 % loss (derived from MEASURE-3's rows, theory by
   Mathis), not the client's asking; `backward.mjs` reproduces them by rate alone. Cure: bytes ahead of the window.
Fixtures: synthetic 1×1 frames, the stand-in wire and decoders; no DBT volume, no clip, no browser timing.
*For the owner:* scrolling into a group whose bytes were still arriving made the client start that group over from
its first frame, and sometimes a frame then failed with an error. Now it asks only for what it lacks: on a fast link
nothing changes; when you scroll faster than the link, ~40 % fewer frames and no error (simulated link). The other two
slow spots are the cache's to fix (the rock) and the link's (backward on a lossy LTE link). No decision needed.
