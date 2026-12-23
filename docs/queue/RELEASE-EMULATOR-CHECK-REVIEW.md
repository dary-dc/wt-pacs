state: done
started: 2026-12-23 15:44 UTC
heartbeat: 2026-12-23 15:50 UTC
by: geVtyPqY
outputs: docs/queue/RELEASE-EMULATOR-CHECK-REVIEW/review.md on claude/work-ledger (a5c0cbcd3); reviewed claude/release-emulator-check cf31bcd8d, PR 749

## Plan

Blind review of a measurement (§Reviews, queue-measure-2026-12-22.md), branch `claude/release-emulator-check` at cf31bcd8d, PR 749.
1. Page pushed before the first counted run: c96b0b9e6 / 5b49720cf against run 51349515684's head commit and start time.
2. Rows are what the page says: arms, scenarios, rounds, seeded interleave; count units and visits from raw/.
3. Recompute every number in §Results from the raw rows with a script; misses and voids reported.
4. Claim inside fixtures: behaviour only, no time quoted; Wi-Fi fault's cause labelled derived; read downloader.js lost() to check it.
5. Arm below its best: 0318beb2d built and served as it ships; the emulator's harness equal for both arms.
6. Code: the cell's workflow (permissions, pins, push trigger only), the gate fix cf31bcd8d, nothing outside the brief; gate run on cf31bcd8d read.
Ends "ready to merge: branch, commit" or fix rows (minors gathered, no fix row for doc wording alone).

## Resume

2026-12-23 15:44 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. Blind review of `claude/release-emulator-check` at `cf31bcd8d` (PR 749): `docs/queue/RELEASE-EMULATOR-CHECK-REVIEW/review.md` on claude/work-ledger.
Held, each rechecked: the page (`c96b0b9e6`, corrected `5b49720cf`) was pushed before counted run 51349515684 (created 13:56:23Z on `e2c9d6f07`). The rows match the plan: 66 units, 84 visits, 3 seeded rounds, no void. Every fail and digest count recomputes from `rows.jsonl`. `visits_test.py` passes and catches two mutants. Gate green at `cf31bcd8d`. The merge onto `claude/release-v0` (987a442d2) is clean.
No blocker: the verdict (one fault, new in the release, on Wi-Fi loss; everything else passes with every frame exact) stays inside the named fixtures.
Minors, for the gathering row:
m1: `docs/lines/release.md` is 12 571 bytes on the merged tree, over 12 288.
m2: "on the WebSocket for the rest of the visit" contradicts `dialEither` at `19b9465fa` (it flips back to WebTransport when the WebSocket dial fails). The rows never record which carrier a Wi-Fi visit used. The design line labels the move *measured*. Only one failed WebSocket module import is measured.
m3: no module or metadata request is logged in any counted unit (the setup run's log holds 32), so the logs can't confirm the cold open or the arms' own modules. Name it as a limit.
m4: `visits_test.py` runs in no CI.
m5: "1 of 6" is 1 of the 6 release Wi-Fi visits, out of 12.
m2 is also input to WIFI-LOSS-WEBSOCKET-FIX (in flight), which already rewrites those lines.
No line doc is touched: a review has no branch of its own.
For the owner: the Android check was done properly and its conclusion holds. Pictures are exact everywhere and the only problem is with Wi-Fi switching. The explanation of why overstates one detail, and its fix is already under way.
ready to merge: claude/release-emulator-check, cf31bcd8d
