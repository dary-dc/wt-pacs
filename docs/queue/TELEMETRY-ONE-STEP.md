state: started
started: 2026-12-06 00:37 UTC
heartbeat: 2026-12-06 00:40 UTC
by: gPP7UXqK
outputs: claude/telemetry-one-step, from claude/release-2026-12-04 (not yet pushed)
## Resume
2026-12-06 00:40 UTC: design settled, building (nothing pushed yet on claude/telemetry-one-step). The plan:
1. One name *telemetry*: `?metrics=1` becomes `?telemetry=1` (the list's checkbox too); the panel element, `metricsText`, `View/controller.metrics()` and the downloader's `metrics` message renamed; `client/viewer/visit-report.js` becomes `telemetry.js`. The receiver's wire names (`/visit-report`, `VISIT_REPORTS`, `visits.log`) are kept: a deployed host's; their rename is proposed, not done.
2. `?telemetry=1`: the panel shown and the report sent at each hide, no question, the kept answer untouched, without waiting for the host's offer; a person's *Send* sends with no panel (nobody shown it unasked). One poll a second feeds both (the 5 s report poll deleted).
3. The question reworded: one press settles it for good on this device; *telemetry* toggle in the bar turns it off in one press.
4. Delivery clock in the controller: `allViewableMs`, `allExactMs`, decode mean by kind (view, level, exact, the exact-on-request frames included); report `series.fillFrames` (whole series iff equal to `frames`); schema 3.
5. One more send when the fill completes (covers a tab killed while visible after the fill).
6. Tests first, mutated; ADR §8 and client/README corrected in place; glossary; lab/visit-report/check.mjs extended (nginx installed by apt here, series-server release build); gate --quick.
