state: done
started: 2026-12-04 08:46 UTC
heartbeat: 2026-12-04 09:08 UTC
by: EVEZxa2H
outputs: claude/report-first-picture at b2a80b61e (on 5c0a509a8); no PR, for the next release, not merged; REPORT-FIRST-PICTURE-FIX-REVIEW is next
## Result
* **B1 closed** (*measured*). `server/dev-server.py` keeps a report whose body matches `{"schema":[12],...}`, as the deploy's nginx template does (`[12]`). New test `test_visit_reports_of_schema_1_and_2_kept_and_3_not` in `server/dev-server.test.py`: red on 5c0a509a8 (only the schema 1 line kept), green after. Four mutants of the pattern (`1`, `[2]`, `[123]`, `[1-9]`) each killed by it. Live: `dev-server.py --visit-reports F`, curl POST of schema 1, 2 and 3: all 204, F holds the lines of 1 and 2 alone.
* **N1 closed**. ADR `docs/adr/telemetry-in-production.md` §8, `firstExactMs`: "on the view's delivery, the first *Lossless* press's, null without one; on the exact and level deliveries, the first whole exact frame". `docs/lines/client.md` says so.
* **Gate**: `scripts/gate.sh --quick` green on b2a80b61e (exit 0), its usual skips (numpy, lavapipe, the ingest builds, fetched stacks, Firefox, no nginx so `check_equivalence.sh --local` skipped).
Fixtures and limits: one container, loopback, Python's http.server; synthetic bodies `{"schema":N,"a":1}` only, no browser visit re-run (the page did not change); the nginx template not run here (no nginx), read only.

**For the owner.** The review found that the small development server, the one the lab's checks run against, still accepted only the old version of the visit report, so every report the new page sent there was answered "saved" and thrown away. It now accepts versions 1 and 2, exactly as the deployed server does, and a new test sends versions 1, 2 and 3 and checks that only the first two are kept; the test failed before the fix and catches each wrong variant of the rule tried. One sentence in the design record now says that on the lossless and preview deliveries the "first lossless frame" time is filled in. Nothing on screen changes. It waits for its blind review and the next release.
## Resume
Done. Next: REPORT-FIRST-PICTURE-FIX-REVIEW (blind) on claude/report-first-picture at b2a80b61e.
