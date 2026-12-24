state: done
started: 2026-12-24 03:16 UTC
heartbeat: 2026-12-24 03:35 UTC
by: arrrUdmf
outputs: docs/queue/REPORTS-IN-SERVER-BUILD-REVIEW/findings.md on claude/work-ledger; reviewed claude/reports-in-server-build 77ada80fa, PR 795; not merged

## Plan
Decides: whether `claude/reports-in-server-build` 77ada80fa (PR 795) is ready to merge into `claude/release-v0`, or what fix rows it needs.
1. Read the design (PR 783, `claude/reports-in-server`'s page) and the build brief; diff the branch against its base 8d8f81d40.
2. Code: read server (reports.rs, websocket.rs, server.rs), start scripts, page, deploy against the design; look for the simpler form and anything outside the brief.
3. Rerun the claims: server tests, deploy tests, page tests, `lab/visit-report/check.mjs`; redo a sample of the 27 mutants plus my own.
4. Measurement: page pushed before the counted run; rows recomputed; claim inside its fixtures.
5. Lines counted again against the design's estimate. Line-doc size step on the merged tree.
Ends "ready to merge: branch, commit" or appends fix rows and their review.

## Resume

2026-12-24 03:24 UTC: B1 (exact service keeps reports, off-switch unreached), B2 (lab/phone/viewer_cells_dry.sh passes removed --visit-reports) found; mutants running (/tmp/claude-0/mut/out.txt). Next: findings.md, fix rows, done.
2026-12-24 03:20 UTC: Server lib tests rerun: 172 pass, 4 ignored (release, /tmp/claude-0/target). Found B1 candidate: compose's exact service gets --reports (VISIT_REPORTS unset defaults 1). Next: mutants, deploy/page tests, clippy, lines, findings.
2026-12-24 03:17 UTC: Plan pushed; reading the diff 8d8f81d40..77ada80fa (worktree /tmp/claude-0/rb); server lib tests building (CARGO_TARGET_DIR=/tmp/claude-0/target cargo test --lib --release). Next: tests, mutants, start/page/deploy read, lines.
2026-12-24 03:16 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: two blockers, not ready to merge; fix rows appended (REPORTS-IN-SERVER-BUILD-FIX and its review). Findings: `docs/queue/REPORTS-IN-SERVER-BUILD-REVIEW/findings.md`, on PR 795 `claude/reports-in-server-build` `77ada80fa`.
Rerun (this container, behaviour only): server lib tests 172 pass, 4 ignored; compose, start, entrypoint and deploy tests pass; comment budget and line-doc size ok; +257 server product lines recomputed; both timing runs' medians and Fisher p recomputed from the rows; protocol pushed before run 1.
Mutants (mine, 7): 2 caught; 5 survive: the 503 answer, the body's and the head's deadline, a full writer queue, the rate's eviction (m1, m2).
B1: compose's exact server runs `server-start.sh` with no `VISIT_REPORTS`, read as 1, so on a supplied certificate it keeps reports POSTed to TCP 4434 in its container layer, 64 MiB a day, read by no one, and the host's `VISIT_REPORTS=0` does not reach it.
B2: `lab/phone/viewer_cells_dry.sh` passes the removed `--visit-reports` to `dev-server.py`, which now refuses to start, so the phone harness's dry run and its no-report check cannot run.
Minors m3-m6: `time` (already in the tree) for the hand-written civil date; a removed file still hashed by `check_equivalence.sh`; two stale docs; two wording points on the timing page.
Holding: the design as reviewed, one parser, the typed check, the day file, nginx's receiver gone, the page offering only where `reports_url` is named, the listener on hyper within the floor; the change-over and old-page claims read true.
In plain words: the move of the visit reports from nginx into our server is built as you approved and works, but it also left a second, unwanted receiver open on the exact-series server that your off switch does not reach, and it broke a lab script for the phone runs. Both fixes are small; the fix row makes them and its review then says ready to merge.
Owner: nothing to decide.
