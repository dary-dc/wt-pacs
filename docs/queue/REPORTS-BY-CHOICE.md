state: done
started: 2026-12-18 16:07 UTC
heartbeat: 2026-12-18 16:21 UTC
by: t8tJqKDj
outputs: claude/reports-by-choice a8e6d3f94, PR 572

## Resume

2026-12-18 16:20 UTC: 3ecf29e2f pushed: telemetry-check.mjs (dev-server, 6 mutants each caught), CI image step in gate.yml (not run: no docker daemon here; runs on claude/release-* push), docs. Next: gate --brief, line doc, draft PR, done.
2026-12-18 16:10 UTC: 597ef933a on claude/reports-by-choice: entrypoint on unless 0 (deploy/entrypoint_test.sh, mutated), list/viewer offer only where kept, lab host and CI page checks VISIT_REPORTS=0. Next: lab/visit-report/check.mjs list cases, a CI image check (deploy), docs (deploy/README, ADR §7 §8, defaults, client/README), line doc, gate --brief, PR.
2026-12-18 16:07 UTC: claimed. Next: the brief.

## Result

Done on `claude/reports-by-choice` a8e6d3f94, draft PR 572 into `claude/release-v0`.
Built: the web host keeps reports unless `VISIT_REPORTS=0` (unset, empty or 1 keep them; any other value stops the container, named); the list offers its telemetry box only where `GET /visit-report` answers 204, asked as the rows are drawn; `?telemetry=1` still sends from the start, but the bar's box that says it sends shows only after a 204, and any other answer stops sending and leaves the panel alone. The lab host's deploy.sh and CI's four page checks write `VISIT_REPORTS=0` out. The README's crontab cap is gone: the log grows until the operator moves it (worst case about 71 MB a day, derived). Nothing trims, rotates or copies.
Measured (checked, nothing timed): `client/viewer/telemetry-check.mjs` in headless Chromium against dev-server.py with and without `--visit-reports`: the list's box, a series opened, the tab hidden, the visit's id read back; the same through Send; without, no box, no question, `?telemetry=1` shows its panel, no box, no line. Six mutants caught. `deploy/entrypoint_test.sh`: three mutants caught; runner_test: the lab's off fails without the export.
Fixtures: the grey 16-bit contract frame in 3 to 5 frame series; one Chromium, one machine.
Not run: the full gate (no WASM client build in this container, so it stopped at prerequisites: gate.log), and the new CI step against the web image (no Docker daemon here; gate.yml runs on a push to claude/release-*, so it first runs at the review's merge). The review should read that run.
For the owner: anyone who says yes to telemetry now has their report kept by default. A deployment that wants no reports sets VISIT_REPORTS=0, and then the page offers telemetry nowhere, so it never looks like it is sending reports that get thrown away.
