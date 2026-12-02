state: done
started: 2026-12-02 22:46 UTC
heartbeat: 2026-12-02 23:05 UTC
by: hRwGqgde
outputs: PR 474 body §Review (not merged: blocker B1); docs/queue/FIT-SWITCH-FIX-REVIEW/ (findings.md, race.test.mjs, gate.log); rows FIT-SWITCH-FIX-2 and -REVIEW appended
## Resume

Done. Nothing more is owed by this row; FIT-SWITCH-FIX-2 is due (latest 12-03 02:30), then its review (04:00). The
line doc (`docs/lines/client.md` on `claude/fit-switch`) is left to FIX-2, which owns that branch's next commit.

## Result

1. Blind review of PR 474 at 18b9189f2 (parent `claude/eval-release` 8233112a7, unmoved). Not merged.
2. **B1 (blocker, measured in unit tests):** under `?delivery=level` the store trims to its budget before the controller
   lets a level picture go; a level picture landing after its whole into a full store evicts another frame's whole,
   which the fill does not ask again until a step. Reachable on dbts_b1 on a phone (window 15 of 50). Three failing
   cases: `race.test.mjs`. Fix proposed: decide in `Controller.take` before `store.put`.
3. Minors: m1 one level a series (L = 1), against Amendment 3's "smallest level at least the screen" (documented limit;
   never stretched holds); m2 the level is decided once at boot (rotation); m3 the fill ratios compare 16 view frames
   with 15 exact wholes.
4. Held: never stretched, the fallback on the status line, the final frame checked by its digest, the default path a
   tie (FIX's A/A/B rows reproduced), the level rows reproduce the summary's medians.
5. Full gate on 18b9189f2: green (decoders rebuilt to the committed bytes); five skips by name (gate.log).
6. Fixtures and limits: dbts_b1 only for level (2560 x 3328, 50 frames, 107 MB exact); 4-core container, SwiftShader,
   headless Chromium, Python relay; no phone, no real link, no Firefox; B1 shown in unit tests, not in a browser run.

For the owner: the resolution-preview switch does what Amendment 3 asks (it never enlarges, it says on screen when it
falls back, every final slice is checked bit for bit), and it does not slow the default view. But one ordering bug
blocks the merge: the device holds at most about 15 full slices of the largest volume in memory, and when a slice's
small preview arrives late (two decoders can finish out of order), making room for it throws out a different full
slice that the fill then never asks for again, so one slice of the window can sit missing until you scroll. The fix
is a few lines (decide before storing, not after) and is queued as FIT-SWITCH-FIX-2, with its review by 04:00 UTC; if
it misses that, `level` stays out of Thursday's release and `view` is unaffected either way.

Owner decisions: none.
