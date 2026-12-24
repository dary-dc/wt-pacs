state: done
started: 2026-12-24 05:13 UTC
heartbeat: 2026-12-24 05:34 UTC
by: r5A4VyrS
outputs: claude/view-memory-report 2b23a2714, PR 807

## Resume

2026-12-24 05:20 UTC: 05:20: PR 807 draft at bd3f8ee08; local gate stops at prerequisites (no wasm32 target, no wasm-pack: not installed); its non-browser steps pass but 3 ts builds; next: read CI's gate on PR 807, then done
2026-12-24 05:17 UTC: 05:55: docs at c68aae758; all 17 mutants killed; next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/VIEW-MEMORY-REPORT/gate.log), then a scratch browser check of a real report, PR
2026-12-24 05:16 UTC: 05:40: code and tests at d8d6a025d on claude/view-memory-report (schema 5, memory group, nginx/dev-server accept 5); next: mutate each field, browser check of a real report, ADR §8 rows, gate, PR
2026-12-24 05:13 UTC: claimed. Next: the brief.

## Result

Built: the load report's `memory` (schema 5) on `claude/view-memory-report` at 2b23a2714, draft PR 807 into `claude/release-v0`; VIEW-MEMORY-REPORT-REVIEW is next.
Fields: `windowFrames`, `windowMiB` (the memory window the view was sized to), `frameBytes` (one decoded frame, `decodedBytes` now shared with `memoryWindow`), `tabBytes` (`measureUserAgentSpecificMemory()`, asked once at rest after the fill as the review's M2 asked; null until it resolves), `discarded` (`document.wasDiscarded`). `navigator.deviceMemory` was already `device.memoryGB`. Nothing stored; no `sessionStorage` flag (the owner's choice).
Receiver: nginx keeps schemas 1-5 and drops an automated visit's of 4 or 5; dev-server keeps 5. ADR §8's table, the report's page, deploy/README follow.
Tests: one per field (telemetry, controller, visit_kept, dev-server); 17 mutants, all killed (`docs/queue/VIEW-MEMORY-REPORT/mutants.txt`).
Measured once by hand, on the real page (a 3-frame synthetic grey series, ?telemetry=1, one container, headless Chromium 159, software GL): the fill's send carries 5242 frames, 256 MiB, 51 200 B, tabBytes null; a hide 25 s later carries 5 467 975 B (resolved 17.9 s after the ask); with the ask removed, null (`page-check.txt`).
Found: Playwright's default headless shell has no measureUserAgentSpecificMemory (SecurityError "not available"); full Chromium does. Lab checks on the shell read null. Written into ADR §8's row; nothing else to do, the product is unaffected.
Not run: the full gate, which stops at its prerequisites here (no wasm32 target, no wasm-pack; not installed). Its runnable steps pass but the base's 3 unresolved links and 3 steps needing the WASM or telemetry build (`steps.log`). No CI: gate.yml does not run on this branch or on PRs into release-v0, so the review's merged-tree gate is the first full run.
Limits: no phone, no Safari or Firefox; tabBytes is Chrome-only and arrives only on a hide at least ~20 s after the fill.
For the owner: the report now tells, per visit, how big the view's memory window was, how much one picture costs, how much memory Chrome says the tab used, and whether the browser had thrown the tab away before. Once reviewed and merged, real visits from real phones answer whether the fixed 256 MiB is safe, with no extra stored data.
