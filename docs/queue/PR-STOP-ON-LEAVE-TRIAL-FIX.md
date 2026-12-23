state: done
started: 2026-12-23 22:18 UTC
heartbeat: 2026-12-23 22:22 UTC
by: sxAHXQGx
outputs: claude/pr-stop-on-leave, 3c720971d, PR 780

## Resume

2026-12-23 22:21 UTC: (1)-(4) done at 969044bdf; mutants.py: 17 killed, 18 no longer applies (its line removed); next: line doc, gate --brief, line-doc size on merged tree, PR 780 body
2026-12-23 22:19 UTC: plan (1)(2) done at 821466418: #left asks ahead, 3 tests each mutated; next: (3) m3 m4 on docs/client/evidence/exact-stream-stopped-on-leaving.md, (4) counted visits read, mutants.py rerun, gate, PR 780 body
2026-12-23 22:18 UTC: claimed. Next: the brief.

## Result

Done on `claude/pr-stop-on-leave` `3c720971d` (PR 780, draft, into `claude/one-downloader-trial`), by the brief's plan:
(1) B1 fixed: `#left` ends with `this.#askExactAhead()` and its `#askedAhead` line is gone (m2), one line in and one out; no controller test failed.
(2) Tests (measured: run and mutated): the review's probe as `stopOnLeave asks a pressed slice again on return ...`, which fails at `ca1304563`'s controller; `... never asks a left slice while it is only near` (2 to 3 does not re-ask 1), which kills M1's mutant; in `consumer.test.mjs`, a cancelled frame can be asked again, which kills m1's. `mutants.py` rerun at the fix: 17 of 18 killed; the 18th's text is the removed line (m2).
(3) m3 and m4 corrected in place (derived from the rows, recomputed): on LOSS the 254 kB is 0.08× of PR's 3.07 MB exact session, and the stops are 2 in 26 visits and 1 in 21 (DEEP18 2 in 8, 1 in 3). XJ's link bytes are given as sent for each byte needed, then MB. A sentence notes that the need includes the exact frame, with the figures against the fill alone.
(4) Read in `run.mjs`: each counted visit has one press and one jump to an unpressed slice, so `#left` had nothing else to ask, and REL and PR never cancel. The page says so, and there is no rerun.
Checks: controller 83/83, consumer, downloader, the TS session's tests, `tsc`, the comment budget, and the line-doc size on the tree merged onto `claude/one-downloader-trial`. `scripts/gate.sh --brief` stops at its prerequisites here (no WASM client, no wasm-pack; log in this row's folder).
Fixtures: one container, headless Chromium, the link relay, `dbts_b1`; no phone.
For the owner: the cancel-on-leave switch had one bug. A reader who pressed Lossless, left, and came back while another slice's lossless transfer was being cancelled never got the lossless frame. One line fixes it. The measured run never hit that path, so its numbers stand. PR-STOP-ON-LEAVE-TRIAL-FIX-REVIEW is next.
