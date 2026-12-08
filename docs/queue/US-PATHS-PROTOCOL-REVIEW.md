# US-PATHS-PROTOCOL-REVIEW

state: done
started: 2026-12-08 18:08 UTC
heartbeat: 2026-12-08 18:11 UTC
by: GD1uupBv
outputs: claude/us-element 130618eaf, 9bd60e329 (us-element.md §7.4: two blockers fixed before any row; docs/lines/codecs.md); findings here; nothing built, nothing run, no PR

## Resume
Done. Next: US-ELEMENT-BUILD once US-ELEMENT-DESIGN-REVIEW is done too; it carries M1 to M3 below.

## Result
Read blind: claude/us-element at 927772462, docs/design/us-element.md §7, against the brief (one definition per measure across
arms, biases named, predictions before any row, nothing favouring an arm). §7 holds no result. Checked: every Chromium quote of
§7.2 fetched at tag 158.0.8127.135 and found verbatim (limits.h, video_renderer_impl.h/.cc, video_renderer_algorithm.cc,
video_frame_submitter.cc, video_frame_compositor.cc); every code claim against claude/release-v0 (VIEW_MEMORY 256 MiB, memoryWindow's
one byte a sample at 8 bits, Cine's timeout source the product's default and its skip of a late frame, Cine.log's fields);
§7.1's window table re-derived (all rows hold, and 70 s and 43 s at 1 GiB); the arms, fixtures, mutants and phone time against the brief.

**Blockers, fixed in §7.4 (130618eaf), before any row.**
* **B1** Measure 4 read CPU over each fixture's whole span and PSS growth over the run's start, while the predictions split CPU by
  loop 1 and loops 2-3 and PSS by fixture: as written they could only be read by choosing spans after the rows. Now: two spans a
  fixture (loop 1; loops 2-3), PSS over each fixture's own baseline at its fresh view after a forced collection.
* **B2** P2 never said when play starts against the bytes and the fill, nor how E loops, though loop 1 is a measure with its own
  predictions. Now: every byte handed at measure 1's start, play called at measure 1's end, E loops by its loop attribute (a seek a
  boundary), O by its clock's wrap.

**For the build (no blocker).**
* **M1** E's unreported frames (a presentedFrames gap) are out of the on-time share's denominator; report the share with them
  counted late and counted on time, so the verdict is a bound and cannot favour E.
* **M2** O's presentation is inferred (the first vsync after the paint's end): two O paints before one vsync both read on time
  though the first is never shown. Count the earlier as not shown (possible at 60 Hz only, when a paint lands 14.5-16.7 ms late).
* **M3** t0 is one frame's presentation; a one-vsync anchor error moves every frame of the loop. Anchor on the median of
  presentation minus i/32 s over the loop, or state the bias.
* Nits: n1 the permalinks' line numbers drift (limits.h 27 not 26, video_renderer_impl.h 351 not 349, .cc 471 and 700, submitter
  500, algorithm 90/99/123/167 not 63/166); n2 "frames that end before the target are not kept" holds only when
  min_buffered_frames_ is 1 or cant_read (video_renderer_impl.cc about 648), else they accumulate; n3 how the E frames decoded for a
  seek's preroll enter totalVideoFrames is not read.

Fixtures and limits: a reading, nothing run; sources at Chromium 158 only (viz's overlay rules unread, as §7.3 says); the protocol's own
limits stand (one S23, no breast cine, verdicts provisional for breast).

For the owner, in plain words: the plan to compare the browser's own video player with our path on your phone is sound and fair,
and every source it quotes says what it claims. Two holes would have let the numbers be read after the fact in whichever way looked
best: when playback starts and how each path loops, and over which stretch the CPU and memory are counted. Both are now fixed in the
plan, before anything is run. Three smaller points go to the build. Nothing needs a decision from you.
