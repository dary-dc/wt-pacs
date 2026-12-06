state: started
started: 2026-12-06 00:37 UTC
heartbeat: 2026-12-06 01:19 UTC
by: gPP7UXqK
outputs: claude/telemetry-one-step at a57cbb7e3 (from claude/release-2026-12-04 abc59e2c7)
## Resume
2026-12-06 00:40 UTC: design settled, building (nothing pushed yet on claude/telemetry-one-step). The plan:
1. One name *telemetry*: `?metrics=1` becomes `?telemetry=1` (the list's checkbox too); the panel element, `metricsText`, `View/controller.metrics()` and the downloader's `metrics` message renamed; `client/viewer/visit-report.js` becomes `telemetry.js`. The receiver's wire names (`/visit-report`, `VISIT_REPORTS`, `visits.log`) are kept: a deployed host's; their rename is proposed, not done.
2. `?telemetry=1`: the panel shown and the report sent at each hide, no question, the kept answer untouched, without waiting for the host's offer; a person's *Send* sends with no panel (nobody shown it unasked). One poll a second feeds both (the 5 s report poll deleted).
3. The question reworded: one press settles it for good on this device; *telemetry* toggle in the bar turns it off in one press.
4. Delivery clock in the controller: `allViewableMs`, `allExactMs`, decode mean by kind (view, level, exact, the exact-on-request frames included); report `series.fillFrames` (whole series iff equal to `frames`); schema 3.
5. One more send when the fill completes (covers a tab killed while visible after the fill).
6. Tests first, mutated; ADR §8 and client/README corrected in place; glossary; lab/visit-report/check.mjs extended (nginx installed by apt here, series-server release build); gate --quick.
2026-12-06 00:43 UTC: steps 1-5 of the plan pushed (`9932a2dd8`): unit tests green (controller 72/72, telemetry 9/9, screen, list, consumer, downloader, dev-server 16). The receiver's schema filter is [1-3] (nginx template, dev-server). Next: mutants of the new tests; lab/visit-report/check.mjs extended (address, schema 3, the send at the fill) and run (nginx from apt, series-server release build); docs (ADR §8, client/README, glossary, README, docs/lines/client.md); gate --quick.
2026-12-06 00:47 UTC: mutants pushed (`lab/visit-report/mut.sh`: 11 of 11 killed after one test tightened; `lab/demo-metrics/mut.sh` 10 of 10 on the new names); the check extended and green, 45 ok (`lab/visit-report/rows/check-1206-telemetry.txt`). A mutant left applied by a cut-short run was restored in `061b0257f`. Running: four browser mutants of viewer.js through the check. Next: docs, gate --quick, result.
2026-12-06 00:52 UTC: docs pushed (`778851488`). Browser mutants of viewer.js through the check: re-running (the first pass showed a race in the check, fixed, and a duplicated guard, removed). Next: timing against the parent, interleaved (`lab/visit-report/fill.sh /home/user/parent 256 12`, parent worktree at abc59e2c7), gate --quick, PR, result.
2026-12-06 01:19 UTC: page mutants 4 of 4 killed (`lab/visit-report/mut-page.sh`, rows `mut-page-1206.txt`); timed against the parent, 24 rounds interleaved: a tie (`lab/visit-report/rows/fill-1206-telemetry.*`). Gate --quick running (wasm client built, decoder vendor fetched, ingest requirements installed here). Next: gate result, draft PR into claude/release-2026-12-04, result.
