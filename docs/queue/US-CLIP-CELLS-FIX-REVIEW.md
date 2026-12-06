state: done
started: 2026-12-06 19:36 UTC
heartbeat: 2026-12-06 19:39 UTC
by: p7FuNYYv
outputs: findings in this file; this status folder (fixcheck.py, fixcheck.out: an own reading of lab/clip-switch/rows/ at f0c984a26); US-CLIP-CELLS-FIX-2 and -FIX-2-REVIEW appended; nothing changed on claude/us-clip-cells, nothing merged
## Resume
Done. Nothing to resume. Next: US-CLIP-CELLS-FIX-2 (words only, F1 and F2 below), then its review.
## Result
Labels: *measured* (US-CLIP-CELLS's rows), *derived* (read here by `fixcheck.py`, written without opening the review's `lead.mjs`
or `summary.mjs`'s prediction). Fixtures as the row's: `uscine_crc1`-`3` (21-28 frames, 552 x 421, 32/s, grey liver, one scanner),
`usb_cine` (64 frames, lossy-sourced; a check); one 4-core cloud host, headless software decode, a clean 19 ms relayed link, no loss;
150 valid loads (the VOID cells left out as the row left them). Nothing re-timed. Per load: *T*0 = median over frames >= 5 of
a_i - (b_0 + ... + b_i) / G; the in-order T_sf from it; frame 0's lag in mean frame transfer times; a least-squares slope of a_i on
the cumulative link time (1 = the link delivers at its nominal rate).

1. **Every number of the correction reproduces** (*derived*). At 0.8 x G*: in-order T_sf 655, 684, 712 ms against 658, 689, 718
   measured (+0.5 to +0.8 %); at 0.5: +0.6 to +0.8 %; `usb_cine` +1.3 % and +2.1 % ("2 %" rounds it). Frame 0's lag 4.15-4.40 frame
   times (medians; loads 3.95-5.15), late against the in-order model by 127-131 ms at 0.8 ("about 130"); §1's wait less the lag
   29, 56, 78 ms against 33, 61, 83 measured; zero-wait ratio (N - lag)/(N - 1) 0.836-0.883 ("0.84-0.88"), `usb_cine` 0.960-0.962.
   The fit is sound where it is used: slope 0.97-1.02 at 0.5 and 0.8, *T*0's spread over frames 23-73 ms.
2. **The mechanism is supported as link sharing.** The lag is constant in frame times across rates (4.2-4.4 at 0.5 and 0.8, 4.0-4.2 at
   1.25), so the delay scales with b/G, not a fixed start cost such as the decoders' warm-up; frames 0-2 complete in shuffled order,
   3 and 4 just after, in every load at 0.5 and 0.8.
3. **F1 (major, words; must be fixed before the release carries the page): the correction claims the in-order fit on both sides of G\*,
   and the rows show it only below.** Scope: "counted from the first ask, the exact clip's stall-free start follows §1 on both sides
   of G*"; §5: "the clip is ready to play exactly when the simple theory says, no sooner"; `docs/lines/codecs.md`: "counted from the
   ask, the stall-free start follows the theory". At 1.25 x G* E's T_sf is later than the in-order model from the same load's fit by
   83, 80, 75 ms (medians; loads 69-103), at 2 x G* by 49, 38, 49 (26-73): above G* the start is frame 0's, delayed by the same
   in-flight share (lag 4.0-4.2 at 1.25, 1.9-2.8 at 2). Weaker there: the slope is 0.81-0.95 and 0.69-0.86, the link not full, so
   the fit is less sure. No verdict moves: rule 1 counts from the first picture, and a later start above G* makes the threshold no
   less conservative. Words proposed: Scope "... follows §1 below G* (0.5 and 0.8, within 1 %); above it the start is frame 0's,
   later than §1 by its in-flight share (about 75-85 ms at 1.25 and 40-50 at 2 x G*, **derived**, the link not full there)";
   §5 "... ready to play when the simple theory says below that rate, no sooner, and a little later above it"; codecs.md
   "follows the theory below G* (above it, later by frame 0's share of the link)".
4. **F2 (minor, words): "the downloader keeps about four frames in flight" names a side the rows do not isolate.** The exact fill is
   one opening ask of the whole series (`client/README.md` §Choosing the client, line 622 at f0c984a26) and the server's fill reader
   names one frame ahead (`docs/adr/disk-access.md`, the read-ahead row); the rows show about four frames sharing the link, not
   whether the client, the server's sending or the transport's stream scheduling sets it. Proposed: "about four frames share the link
   at once (**derived** from frame 0's lag; which side sets that depth is not isolated)".
5. Nothing else in the diff (`git diff ed2e6260f f0c984a26`) claims past the rows; the retraction is in place with its old words
   quoted, as `CLAUDE.md` asks. Neither finding is a blocker for the verdicts; both are owed by US-CLIP-CELLS-FIX-2 (appended).

**In plain words, for the owner.** The first review found that the clip test's "surprise" was not real: our exact clip only looked
almost stall-free at 0.8 times the rate because its first frame arrived late, about four frames sharing the link at once, so the
waiting moved before the first picture instead of disappearing. I re-did that arithmetic from the raw timings with my own script
and every number of the correction comes out the same. Two of its sentences say a little too much, though: they say the start
matches the simple theory "on both sides" of the threshold, but the fit was only done below it; above it the start is about 40 to
85 ms later than the theory, for the same first-frame reason. And they blame "the downloader" for the four frames in flight, when
the timings cannot tell whether the browser, the server or the transport sets that number. Neither changes the decision: send the
exact clip alone above the rate, the preview first below it. A small words-only fix row is queued.
