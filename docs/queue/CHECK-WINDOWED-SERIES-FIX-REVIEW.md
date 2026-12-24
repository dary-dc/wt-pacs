state: done
started: 2026-12-24 01:15 UTC
heartbeat: 2026-12-24 01:16 UTC
by: KJCJSyiv
outputs: review of claude/check-windowed-series-fix 7d4622077, PR 786: ready to merge; m1, m2 in Result

## Resume

2026-12-24 01:15 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: claude/check-windowed-series-fix, 7d4622077 (PR 786, on PR 773's b60715f14; the two go in together).
Read against the brief's plan (1): the change is three files (`scripts/stacks_end_to_end.sh`, `docs/FIXTURES.md` §Stacks end to end, `docs/lines/client.md`). Nothing outside the brief changed. The one grep is the simplest form.
Mutants redone (measured, by hand on summary lines in `check.mjs`'s `summary` format, n = 56): the new grep is green on 56/56 with 56 exact, and red on 55/56, on 55 exact, on a whole-series line and on the old wording. The old grep is red on the new line and green on the old one. Not rerun in a browser here.
Derived, checked against `memoryWindow` (client/view/controller.js:76): 256 MiB / (1142×1785×2) = 65 frames ≥ dbts_a1's 56 (12 bits stored, so 2-byte samples). It also gives 1024 and 341 frames ≥ 64 for the clips. So the window is each whole set, and `judge` (check.mjs:525) fails any fill that is not the window. `set -o pipefail` lets that failure end the script.
CI: gate run 51476367984 on 7d4622077 (claude/release-check-windowed-series-fix-ci), all five jobs green. The product log prints "stacks end to end, the memory window exact in the view, of: usb_cine 64, usb_cine_rgb 64, dbts_a1 56". Fixtures: those three pinned sets only. The window's size W is not printed under --brief.
Scratch merge onto claude/release-v0 (f893d7743): clean, and line docs are within 12 288 bytes.
m1 (wording, for the end-of-file gather): `scripts/gate.sh:270`'s step title still says "every frame exact in the page and the view worker". The fix reworded this everywhere else to "the memory window".
m2 (theory, no action): the grep accepts any W/W (32/32 of 56 passes). The window's size is held by `judge`, not the grep. A future set wider than its window would be claimed for the window only, as the script's header now says.
For the owner: the fix is right and small. The release's real ultrasound and breast-tomosynthesis check now reads the viewer check's new report. For these three series every frame is still proven exact, because the viewer's memory budget holds each whole series. One step title still uses the old wording, which the end-of-file gather can fix.
