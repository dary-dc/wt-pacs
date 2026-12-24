# VIEW-MEMORY-REPORT-REVIEW: findings (2026-12-24)

Blind review of PR 807, `claude/view-memory-report` at 2b23a2714, against the brief in `docs/queue-measure-2026-12-22.md`
§VIEW-MEMORY-REPORT and VIEW-MEMORY-BY-DEVICE-REVIEW's M2. Its base is `claude/release-v0`'s tip 8d8f81d40, so the merged tree is the branch's tip.

## Claims rerun (measured, this container)

* `node client/viewer/telemetry.test.mjs`: 17 pass. `node client/view/controller.test.mjs`: 83/83. `deploy/visit_kept_test.py`, `server/dev-server.test.py`: OK.
* `scripts/comment_budget.sh`: ok. Line docs: none over 12 288 bytes.
* `scripts/gate.sh --quick --brief`: stops at its prerequisites (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; no wasm32 target or wasm-pack here, not installed by rule). `gate.log` beside this file. No CI ran on 2b23a2714 (no check runs; `gate.yml` does not run on PRs into `claude/release-v0`). The full gate on this tree is still owed.
* The page check (`docs/queue/VIEW-MEMORY-REPORT/page-check.txt`) was read, not rerun: it needs the built client.

## Mutants redone (my own 15, not the author's list)

14 killed: `windowMiB`'s 2**20, `tabBytes ?? null`, `discarded ?? null`, both `finite()` guards, `tabBytes`'s rejection handler and its sync-throw wrapper,
`memory` dropped from the report, `SCHEMA` 5→4, the colour and channel terms of `decodedBytes`, dev-server accepting 4, nginx's automated filter on 4 only, nginx's accept of 1–4.
1 survived: `viewer.js` `frameBytes: decodedBytes(meta)` → `frameBytes: 1` (m1).

## Against the brief

All five fields are there: `device.memoryGB` (already `navigator.deviceMemory`), `memory.windowFrames`/`.windowMiB`, `.frameBytes`, `.discarded`, `.tabBytes`.
Read where the report is assembled (`viewer.js` `report()`), no new module, nothing stored, no `sessionStorage` flag. M2 followed: asked once at rest after the fill, the latest resolved value sent.
`measureUserAgentSpecificMemory` needs a cross-origin isolated page: both nginx's template (lines 48–49) and dev-server send COOP/COEP, so production can return a value.
`decodedBytes` split out of `memoryWindow` with the same arithmetic; the view's budget (`Controller` default `memoryWindow(meta)`, `View` given the same `meta`) and the report read the same function on the same metadata.
Changes outside `client/` (nginx, dev-server, gate's step name, deploy/README, ADR §8, the report's page) are the schema bump's and its docs; nothing else moved. The client line doc's one unrelated clause trimmed for size.

## Blockers

None.

## Minors (none blocks; for the minors row)

* **m1** The wiring in `viewer.js` is under no test: the mutant above survives every test. `lab/visit-report/check.mjs` already reads the fill's real report through nginx (line 227) and could assert `memory.frameBytes`/`windowFrames` in one more clause. Behaviour shown right once by hand (page-check.txt). No fix row: no wrong value is sent, only the guard is missing.
* **m2** `memory.windowMiB` is 256 whenever it is not null (whole frames of 256 MiB, rounded), so it says nothing the line does not; what the view can hold for this series is min(`windowFrames`, `series.frames`) × `frameBytes` (the hand check's 3-frame series reports 5242 frames, 256 MiB). Derivable from the line either way; the brief asked for "frames and MiB". Simpler: drop `windowMiB`, or make it the series' bound.
* **m3** ADR §8's `memory.tabBytes` row carries the hand measurement in the table; the measurement's home is an evidence page (CLAUDE.md §Docs). Wording only.

Fixtures and limits: one container, Node and Python unit tests only; no browser run, no phone, no Safari or Firefox; the full gate not run.

Ready to merge: claude/view-memory-report, 2b23a2714 (not merged: the row says so; the full gate on it is owed first).
