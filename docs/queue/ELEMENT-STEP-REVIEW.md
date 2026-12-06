state: done
started: 2026-12-06 09:41 UTC
heartbeat: 2026-12-06 09:50 UTC
by: mJaNUS2B
outputs: findings here; the rerun's rows in docs/queue/ELEMENT-STEP-REVIEW/ (one round a browser, unmutated); ELEMENT-STEP-FIX and ELEMENT-STEP-FIX-REVIEW appended (blocker B1); nothing merged
## Resume
2026-12-06 09:50 UTC: done. Read claude/us-element at 9181bf918. Nothing owed by this row; next is ELEMENT-STEP-FIX. The codecs line doc lives on claude/us-element, which other rows push to; this review wrote nothing there (the fix row corrects the line it moved).
## Result
Reviewed blind: docs/video-containers/evidence/element-step.md, lab/element/clip.py, step.html, step.mjs, step_summary.py and the rows, at 9181bf918.
Host and fixtures of this review: one cloud container, headless Chromium 158.0.8127.88 and Firefox 155.0 (Playwright 1.63 builds), software decode; the clip of §1 rebuilt by clip.py (663 KB, 153 KB, 98 KB, the sizes §2 gives). One round a browser: three opens each, nothing past this host.

Checks that hold:
1. Order: §1 at 441ff0f4e (08:48), probe edd0171a6 (08:52), first rows 5d271fe8e (09:00), fixed rows d37fa9ab7 (09:10), results 9181bf918; §1's text unchanged after 441ff0f4e (diff).
2. Tables: step_summary.py over the rows prints every table row of §2 verbatim (checked line by line).
3. Pixel check cannot pass a wrong frame (measured, the rerun): mutant 1 ms early 188/382 wrong both browsers; 20 ms late 190 (Chromium) and 189 (Firefox) of 382; my own, a clip whose frame 40 carries the number 41: exactly 6/382 wrong an open (40 read as 41 on each forward, back and random move, both rules), every G, both browsers. All three killed.
4. Re-running the whole campaign after the generator fix was right: the first campaign's random cell asked frame 0 on 118 of 128 seeks an open, and its steps were also 0 wrong of 6 876 a browser, so the re-run changed no exactness result and kept one consistent campaign.
5. The rerun holds: 0 wrong or unread of 382 moves in all six opens; costs as §2 (Chromium to the callback 14.9-15.3 ms medians, p90 31.2-31.6 at G 16; Firefox 14.3-15.3, p90 27.3-27.7 at G 16); the wrap not seamless by §1's rule in both.
6. Scope: §2 claims nothing past headless software decode, this host and the synthetic clip.

Findings:
B1 (blocker, the verdict against its own rule). §1: "A G's cost differs from G 1's only when the medians differ by more than the larger of the two opens-to-opens spreads". Unrounded, from the rows: Firefox G 16 forward, median +0.67 ms against a larger spread of 0.37 ms; G 16 back, +0.70 against 0.51: both DIFFER by the rule (G 16 random +0.52 against 0.64, and every Chromium cell and Firefox G 8, do not). §2's verdict, the row's Result line 2 and the codecs line's "no G differs from G 1" are wrong for Firefox's G 16 steps. The rerun agrees in direction (Firefox G 16 back 15.3 against 14.5 at G 1). Fix: state the rule's outcome per browser, G and kind, printed by step_summary.py so the verdict comes from the script.
M1. Deviation (1) says the broken generator "asked frame 0 in 56 of 64 seeks"; the rows of 5d271fe8e show 59 of 64 for each rule (118 of 128).
M2. docs/design/us-element.md's step line and docs/lines/codecs.md present "every step, forward too, decodes from the key frame" as measured; §2 labels it derived (forward and back cost alike). Label it derived there.
M3. §1 promised the presentedFrames gaps per loop; §2 never reports them. Recomputed from the rows: Chromium 125-130 missed callbacks a G over 6 opens (largest gap 2), Firefox 263-266 (largest 5 at G 16). They match the unseen frames, so they support §2's reading that the unseen frames are the callbacks' cadence; add them.
M4. The "over 22 ms" shares (19.5 % and 18.6 % at G 16; 0.1 % and 0.3 % at G 1; 0.1 % and 2.1 % at G 8, Chromium then Firefox) are not printed by step_summary.py; they reproduce exactly, but the brief asks that the tables come from the script alone.
M5 (nit). The fixed generator keeps the low 6 bits of an LCG modulo 2^31, whose period is 64: the 64 "random" seeks are a permutation of frames 0-63, each asked once. Harmless and balanced; say so rather than "pseudo-random".
M6 (process). §1 was pre-registered by the row that ran it; docs/agents/reviews.md (claude/agents-docs) asks for a session that will not run it. The commit order holds, so not a blocker.
M7 (nit). Firefox's wrap gap has a median of 0.76 periods, under one period; §2 does not say why (its expectedDisplayTime across the wrap). Unexplained, not needed for the verdict.

For the owner, in plain words: the browser's own video player really does show exactly the frame asked when the clip is paused and the reader steps; I rebuilt the test clip, re-ran a round in each browser and broke the checker three ways (asking a hair early, asking late, and planting a wrongly numbered frame), and it caught every wrong frame. One sentence of the conclusion is wrong by the test's own rule: in Firefox, with a key frame only every 16 frames, steps forward and back do cost measurably more than with every frame a key frame (about 0.7 ms more on the median, beyond the run-to-run noise), so "the key-frame spacing changes nothing a reader waits for" is true for Chromium and for 8, not for Firefox at 16. That does not change the practical reading (the longer spacing makes one step in five wait an extra screen refresh, which the result already says), but the record must say it right; a small fix row corrects it.
