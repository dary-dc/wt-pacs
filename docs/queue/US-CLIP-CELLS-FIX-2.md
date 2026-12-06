state: done
started: 2026-12-06 20:16 UTC
heartbeat: 2026-12-06 20:17 UTC
by: vKfJZb8j
outputs: claude/us-clip-cells ed2cf3579 (from f0c984a26; words only, two files); no PR, nothing merged
## Resume
Done. Next: US-CLIP-CELLS-FIX-2-REVIEW (`git diff f0c984a26 ed2cf3579`).
## Result
Labels: every number added is *derived*, copied from `docs/queue/US-CLIP-CELLS-FIX-REVIEW/fixcheck.out`; nothing re-timed or
re-derived here. Fixtures as the row's: `uscine_crc1`-`3` (21-28 frames, 552 x 421, 32/s, one scanner), `usb_cine` (a check); one
4-core cloud host, headless software decode, a clean 19 ms relayed link, no loss. `scripts/check_links.py`: 0 unresolved; the rest
of the gate not run (two docs files, no code).

1. **F1** (`docs/client/evidence/clip-delivery-by-rate.md` §3 Scope, §5; `docs/lines/codecs.md`): the in-order fit now claimed
   below *G*\* only (0.5 and 0.8, within 1 % on the sound clips); above it the start is frame 0's, later than §1 by 75-83 ms at
   1.25 and 38-49 ms at 2 x *G*\* (medians, *derived*, the fit less sure since the link is not full), the re-review's table cited.
   §5: "ready to play when the simple theory says below that rate, no sooner, and a little later above it (about 40 to 85 ms)".
2. **F2** (§3 item 3, §5, codecs.md): "the downloader keeps about four frames in flight" now "about four frames share the link at
   once (*derived* from frame 0's lag; whether the client, the server's sending or the transport's stream scheduling sets that
   depth is not isolated)".
3. Left as written on purpose: §2's protocol amendment ("the downloader keeps several frames in flight", a dated record of the
   dry run before the timed rows); correcting a pre-registration would rewrite history. The review may say otherwise.

**In plain words, for the owner.** The clip page said two things a little more strongly than its timings show. It said the clip
starts exactly when the simple theory predicts at every link speed; the check was only done below the threshold speed, and above it
the start is about 40 to 85 ms later, for the same reason the first frame is late. And it blamed our downloader for the four frames
travelling at once, when the timings cannot tell whether the page, the server or the transport sets that number. Both sentences
now say only that. No decision changes: the exact clip alone above the threshold, the light preview first below it.
