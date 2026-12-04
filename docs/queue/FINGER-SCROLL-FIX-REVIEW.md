state: done
started: 2026-12-03 23:46 UTC
heartbeat: 2026-12-04 00:02 UTC
by: dHWDLeYy
outputs: no blocker; merged --no-ff into claude/release-2026-12-03 as 0897c8556 (parent 815b6b9f7 + claude/finger-scroll-fix d50323a54), line doc 328ddf081; gate --quick GATE OK in 631 s on 0897c8556 (FINGER-SCROLL-FIX-REVIEW/gate-0897c8556.txt); finger-check ok on the merged tree, 4 of 4 new cases fail with the fix removed (finger-check-merged.txt, finger-check-mutant.txt)
## Resume
Done. Nothing owed by this row. RELEASE-NEXT-REVIEW (running, by cMXV7UG7) reads a dated branch that now also holds this fix.
## Result
Blind read of the fix (claude/finger-scroll-fix, 3 commits over ba40a884f): touch.js +4 code lines, one test block, one finger-check case, one README sentence, the line doc. Nothing else changed.
1. The fix does only that: the trail keeps `last`, the slice it last showed or started from; at each refresh a current slice other than `last` means another input moved it, and the trail stops. Holds because View.show sets view.current synchronously (client/view/view.js show()), so the trail's own step never looks like another input.
2. A lifted flick still shows every slice the hand covered when nothing else moves: touch.test's "lifted, it shows the rest" case passes unchanged; finger-check's own flick cases pass (measured, headless Chromium 412x915, 50 and 280 synthetic grey slices).
3. The mutant fails: the check reverted (`if (target === null) return;`) fails touch.test ("the slider: the trail shows nothing after it") and finger-check 4 of 4 (walked to 49 or 100 against 2, 250 or 0); dropping the trail's anchor (`if (target === null) last = current();`) fails touch.test at its first case.
4. Gate --quick on the merged tree: green, 631 s; skipped as the log lists (ingest build, numpy/pydicom, fetched stacks, Mesa/Xvfb, nginx, decoders' rebuild).
Minor, not blocking (M1): cine started during a trail moves view.current only at the worker's first painted frame (one cine period, 100 ms at the default rate), so for that period the trail and cine both ask slices; the trail stops at cine's first frame unless that frame is by chance the trail's last one. The node test models cine as a step a refresh, so it does not see this. Theory, from the code; not measured.
Limits: synthetic slices, emulated touch, no phone, no hand; wheel not tried separately (same show() as a key).

For the owner: after you flick and lift your finger, the picture keeps stepping through the slices your finger covered, one per screen refresh, so none is skipped. Before this fix, moving the slider, pressing a key or starting cine during those last steps was overridden: the leftover steps pulled the picture back toward where the flick was heading. Now whatever you touch last wins, and the leftover steps stop at once. I checked it by reading the code, by unit tests, and in an emulated phone browser; then broke the fix on purpose and saw both checks fail. It is merged into the dated release branch, so it is in the release waiting for your word; a hand on a real phone has still not tried it.
