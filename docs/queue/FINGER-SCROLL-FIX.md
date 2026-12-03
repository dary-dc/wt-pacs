state: done
started: 2026-12-03 23:18 UTC
heartbeat: 2026-12-03 23:46 UTC
by: 6Qwk8woj
outputs: claude/finger-scroll-fix (from claude/release-2026-12-03 ba40a884f): dbb532ead (fix + test), 6a1fec904 (finger-check case, client/README.md rule), d50323a54 (line doc); gate --quick GATE OK on 6a1fec904 in 489 s (FINGER-SCROLL-FIX/gate-6a1fec904.txt); finger-check without the fix FINGER-SCROLL-FIX/finger-check-without-fix.txt. Not merged: FINGER-SCROLL-FIX-REVIEW's.
## Resume
Done. Next: FINGER-SCROLL-FIX-REVIEW (a session other than 6Qwk8woj), merging into claude/release-2026-12-03 if no blocker and the gate is green on the merged tree.
## Result
Fixed FINGER-SCROLL-REVIEW's M1 in client/viewer/touch.js, 4 lines: the trail remembers the slice it last showed (or started from); at each refresh, if the current slice is anywhere else, another input moved it and the trail stops (target = null). Nothing else changes.
Tests (touch.test.mjs, node): the slider (to 250), a key (one back) and cine (stepping on) during a lifted 800 px flick's trail on 280 slices: the trail shows nothing after them and the slice stays theirs. Fails without the fix (155 steps shown, not 5). Four mutants (the check removed, made always false, last not updated on a step, last not set at the trail's start) each fail the suite. Every earlier test passes unchanged, including the lifted flick that shows every slice the hand covered.
Browser (finger-check.mjs, headless Chromium 412x915 CSS px, touch through CDP, 50 and 280 grey synthetic slices): new case, a flick from slice 0 lifted, five refreshes, then the slider (2 or 250) or the Home key: measured, the slice stays where they put it; without the fix 4 of 4 fail (walked to 49 or 100). The whole check passes with the fix.
Gate: --quick, green, 489 s; skipped steps listed in the log (ingest build, numpy/pydicom, fixtures not fetched, Mesa/Xvfb, nginx, decoders' rebuild). The wheel is not tried separately: it calls the same show() as a key.
Limits: synthetic grey slices, emulated touch, no phone, no real finger; cine checked in the node rig only.
client/README.md's touch rules gain one sentence: any other input that moves the slice during the trail wins.

For the owner: when you flick and lift, the picture keeps stepping through the slices your finger covered, so none is skipped. Before this fix, if you grabbed the slider, pressed a key or started cine during that second or two, the leftover steps kept going and pulled the picture back toward where the flick was heading. Now the viewer notices that something else moved the slice and the flick's leftover steps stop at once: whatever you did last wins. A flick left alone still ends exactly where your finger took it. Checked by unit tests and in an emulated phone browser; not yet by a hand on a real phone.
