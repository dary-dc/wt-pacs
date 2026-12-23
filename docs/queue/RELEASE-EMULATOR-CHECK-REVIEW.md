state: started
started: 2026-12-23 15:44 UTC
heartbeat: 2026-12-23 15:44 UTC
by: geVtyPqY
outputs: (none yet)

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
