state: done
started: 2026-12-06 10:19 UTC
heartbeat: 2026-12-06 10:18 UTC
by: W4MrhCY5
outputs: claude/us-element c03ec8799 (lab/element/step_summary.py), 61162b402 (docs/video-containers/evidence/element-step.md §2, docs/design/us-element.md step line, docs/lines/codecs.md); ELEMENT-STEP.md Result line 2 corrected here; no PR, nothing merged
## Resume
2026-12-06 10:18 UTC: done. Nothing owed by this row; next is ELEMENT-STEP-FIX-REVIEW (read claude/us-element at 61162b402).
## Result
Fixtures: the rows of ELEMENT-STEP as pushed (lab/element/rows/element-step-2026-12-06/, headless Chromium 158 and Firefox 155, software decode, one synthetic 552 x 420 clip of 64 frames, G 1, 8, 16, 18 opens a browser). No new run; every number below is printed by step_summary.py over those rows (measured there, recomputed here).
1. B1: step_summary.py now prints §1's cost rule per browser, G and move, unrounded. It prints *differs* for Firefox G 16 forward (+0.67 ms against a larger spread of 0.37) and back (+0.70 against 0.51), *same* for Firefox G 16 random (+0.52 against 0.64) and for every Chromium and G 8 cell. Mutant: the bound doubled prints no *differs* (killed). §2's verdict, the design's step line, the codecs line and ELEMENT-STEP's Result line 2 corrected in place, dated, marked *corrected*.
2. M4: the share of callbacks over 22 ms, per kind, printed by the script: G 16 Chromium 18.2-20.8 %, Firefox 15.9-20.9 %; G 1 at most 0.4 %; G 8 at most 0.3 % (Chromium) and 2.7 % (Firefox). The review's pooled 19.5 % and 18.6 % are these pooled over kinds.
3. M3: missed callbacks from presentedFrames, over each open's whole callback stream (the review's count; within loops alone it is 123-124 and 259-262): Chromium 125-130 a G over 6 opens, never two in a row; Firefox 264-266, at most four in a row (G 16). Added to §2's loop bullet.
4. M1: 59 of 64 under each rule (it read 56). M2: "forward too" labelled derived in the design and the codecs line (the evidence already said so). M5: the 64 seeks stated as a permutation of 0-63.
5. Not fixed (out of the brief): M6 (process), M7 (Firefox's wrap gap under one period, unexplained). Checks: check_links 0 unresolved, comment_budget ok; check_personal_paths flags lab/element/colour.sh line 8 ($HOME/data defaults), from ELEMENT-COLOUR-MATCH's commit, not this row's; no gate (a lab script and docs, nothing imports them).

For the owner, in plain words: the step test's conclusion said the key-frame spacing never changes what a typical step costs. By the test's own pre-written rule that was wrong for one case: in Firefox, with a key frame every 16 frames, a typical step forward or back is about 0.7 ms slower than with every frame a key frame, beyond the run-to-run noise. The summary script now applies the rule itself and prints the verdict, so the record can no longer disagree with its rule; the page, the design and the codecs notes say it right, marked as corrected. Nothing practical changes: the bigger effect, one step in five waiting an extra screen refresh at that spacing, was already stated, and the frames shown were exact in every case.
