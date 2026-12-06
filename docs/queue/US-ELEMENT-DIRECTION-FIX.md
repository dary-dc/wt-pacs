state: done
started: 2026-12-06 08:06 UTC
heartbeat: 2026-12-06 08:09 UTC
by: csy89X5u
outputs: claude/us-element 78ba55ed7 (docs/design/us-element.md §3, §5, §6; docs/glossary.md; docs/lines/codecs.md); docs/lines/codecs.md here (m3); no PR, not merged
## Resume
Done 2026-12-06 08:09 UTC. Nothing left to resume. US-ELEMENT-DIRECTION-FIX-REVIEW is next; HW-CLIP-KIT had no status file when this ended, so no
status file was told which lines moved (its brief reads §5 and §6 as they now stand).

## Result

Page text only, nothing built or run, no gate run (docs only: scripts/check_links.py 0 unresolved, check_personal_paths.sh clean).
Both protocols keep their pre-registration and carry a dated amendment line at their head ("Amended 2026-12-06, before any run").

1. **B1, closed** (§5 *The paced run*, *Verdict*): frame i fed to decode() at t0 + i/32 s, due at t0 + (i + 2)/32 s (a stated
   lead of two periods, 62.5 ms); a paced run per run of the round (A B B A, two per arm, now written out under *Arms*), on a fresh
   decoder, its first frame left out; a timer that fires more than a period late counts late and is reported apart (*fed late*).
   "At most 1 %" is pooled over a form's paced frames in hardware rounds, n = 8 x 2 x (62 + 74 + 83) = 3 504 if all rounds are
   hardware (at most 35 late, **derived**), each clip's count beside. Worked case: a warm 6 ms decode fed at its feed time is due
   62.5 ms later, so not late.
2. **B2, closed** (§5 *Each frame records*, §3 a new bullet): the software arm's I420 U and V read first; a frame with chroma all
   128 is *judged* (hardware R against software Y); any other is *chroma not neutral* with its largest offset, not judged; V reports
   how many were judged, *unresolved* if none; the dry run counts them. AV1 §7.2 quoted, re-fetched 08:07 UTC and matched verbatim;
   film grain off is **derived** from ingest.py's lossy_args (--denoise-noise-level=0). Worked case: a bit-exact V frame with chroma
   at 129 is *chroma not neutral*, not *Not exact*.
3. **B3, closed** (§6 cell F): one start for both arms (before the first byte is handed over: MediaSource creation, sourceopen and
   the init segment in E; decoder creation and configure() in W); W's paint named (drawImage on a 2D canvas in the element probe's
   page, no longer protocol A's probe); one end for both (the first requestAnimationFrame after the frame is attached or drawn,
   rVFC's expectedDisplayTime and presentationTime kept beside for E); the bias stated as **theory** (up to one display period each
   arm, E's callback best effort).
4. **B4, closed** (§6 cell P, *Verdict*): 10 opens a form, reloaded, three loops; *without dropped frames* on droppedVideoFrames
   = 0 in at least 9 of 10, with totalVideoFrames >= 63 and the loops' wall time <= 63/32 s + 0.25 s, else a *stall* counted
   apart; presentedFrames gaps described, not judged. Worked cases: a missed rVFC with no drop passes; a 2 s stall with no drop is
   a stall, not a pass. That the counters run on across loops is marked **theory**, checked in the dry run.
5. **Minor**: m1 glossary says "nor DICOM's Data Element (PS3.5 §7.1)", the page says "the video element" where it was bare;
   m2 §3 corrected and re-checked at PS3.6 (08:15 UTC): .7.1 and .7.2 are SMPTE ST 2110-20 video, .7.3 is PCM audio (the review's
   "to .7.3" was half right), .4.204-.205 JPIP; m3 the ledger's 2026-11-10 decision: the correction moved to the bullet's end, marked
   "its first sentence only"; m4 the command reads --lossy 8 8 --exact-series ID --grey8 420; m5 log lines attributed per run by
   wall clock (logcat -v epoch, one clock on the phone), software names c2.android.* and OMX.google.*, a run naming none is not
   hardware; m6 sample durations 1/32 s in the fragments; m7 answered: the fresh-checkout sequence is owed with the tools, said in
   both Commands.

Fixtures and limits unchanged: uscine_crc1-3 (sound, 552 x 421, 21/25/28 frames), usb_cine_long a function check, one phone, no
sound breast cine; nothing measured by this row.

**For the owner, in plain words.** The two phone tests for ultrasound are now exact enough to trust before anyone spends phone
time. A frame counts as late only if it comes out more than two frame-times after it was handed to the decoder, so a decoder that
keeps up passes and one that falls behind is caught. The AV1 standard requires every correct decoder to give the same picture, so
the lossy check now first asks the software decoder whether the grey picture's colour parts stayed neutral; only those frames are
compared, and the others are counted and reported rather than blamed on the phone. "First picture on screen" now starts and ends
at the same moments for both ways of playing, with its small timing bias written down. And dropped frames are counted with the
browser's own counter, with a check that a frozen video cannot pass as smooth. No result changed; nothing was run.
