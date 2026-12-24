state: done
started: 2026-12-24 04:06 UTC
heartbeat: 2026-12-24 05:22 UTC
by: 6G3icHdz
outputs: claude/cine-log-on-ask 9feac3a88, draft PR 808 into claude/release-v0

## Resume

2026-12-24 04:48 UTC: Counted runs under way (rows pushed as they land in lab/frame-clock/rows/cine-heap-2026-12-24.csv); next: the verdict in the evidence file, viewer check --cine, line doc, draft PR into claude/release-v0.
2026-12-24 04:18 UTC: 044e5ffc4: protocol pushed (docs/client/evidence/frame-clock-in-a-worker.md §The cine's paints kept only for a lab), harness lab/frame-clock/cine-heap.mjs, pilot rows. Running the counted runs (~62 min): git worktree add --detach /tmp/wt-before 8d8f81d40; NODE_PATH=$(npm root -g) node lab/frame-clock/cine-heap.mjs --out lab/frame-clock/rows/cine-heap-2026-12-24.csv before=/tmp/wt-before after=$PWD. Full gate cannot run here (no WASM client build: wasm-pack absent); the 41 node tests, comment budget, links run green.
2026-12-24 04:08 UTC: 91e92d34c on claude/cine-log-on-ask: Cine's log only on lab.logCine, three tests mutated. Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/CINE-LOG-ON-ASK/gate.log), then the heap check's protocol in docs/client/evidence/frame-clock-in-a-worker.md, then the runs.
2026-12-24 04:06 UTC: claimed. Next: the brief.

## Result

Done: `Cine` keeps its per-paint log only when given one; the view worker gives one only for `lab.logCine`, which `viewer.js` sets only under the lab's cine lever. No flag added; the per-paint allocation leaves every reader's cine.
Tests: clock (1 000 ticks: none held without a log, 1 000 with), view worker (paints kept only for a lab that asked), view (the start carries the ask); each mutated and failing.
Heap (measured, container, behaviour not a phone's): 10-min product cine, 3 interleaved pairs, Chromium 159 headless, 4 cores, grey 3-frame series at 30 fps; protocol pushed first (044e5ffc4). Before grows 1.53 MB, after 0.22 MB; difference 1.31–1.32 MB, inside the predicted 1.0–1.8 MB. After's 27–42 kB past minute one not resolved from settling; nothing appended (0.2–0.3 MB/h if linear, derived).
The lab's cine lever still reads its draws (60 at 33.3 ms on a 2 s page).
Gate: the full gate.sh stops at prerequisites here (no WASM client build; wasm-pack absent, not installed by rule); its 41 node tests, comment budget and link check pass (3 unresolved links pre-exist on claude/release-v0). CI does not run on this branch.
Evidence: docs/client/evidence/frame-clock-in-a-worker.md §The cine's paints kept only for a lab; rows lab/frame-clock/rows/.
For the owner, in plain words: the viewer was keeping a small note about every frame it painted during a cine, for the whole cine, though only the lab ever read those notes. Now it keeps them only when the lab asks. In a 10-minute cine that saves about 1.3 MB of the view worker's memory, roughly 8 MB an hour. The lab's own measurements still get their notes. CINE-LOG-ON-ASK-REVIEW should run the full gate where the WASM client is built.
