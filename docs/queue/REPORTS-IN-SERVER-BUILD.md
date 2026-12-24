state: done
started: 2026-12-24 02:06 UTC
heartbeat: 2026-12-24 03:12 UTC
by: 1C2vjExw
outputs: claude/reports-in-server-build 77ada80fa, PR 795

## Resume

2026-12-24 03:02 UTC: Run 2 restarted whole at 47737e5ae after a stalled first attempt (kept unread); rows -> lab/reports-in-server/rows/ws-timed-1224-run2.tsv. Next: verdict, ADR §10.7 line, ledger done.
2026-12-24 02:51 UTC: Run 2 running (rows land in lab/reports-in-server/rows/ws-timed-1224-run2.tsv, uncommitted until it ends); then verdict, ADR §10.7, ledger done.
2026-12-24 02:41 UTC: Run 1 pushed f8c52d05b; run 2 (60 rounds) pre-registered, running: lab/reports-in-server/ws-timed.sh /tmp/claude-0/parent-target/release/series-server 60 60 > lab/reports-in-server/rows/ws-timed-1224-run2.tsv
2026-12-24 02:39 UTC: PR 795 open (draft). Protocol pushed 49dd6477d (docs/transport/evidence/websocket-upgrade-on-hyper.md); counted run: lab/reports-in-server/ws-timed.sh /tmp/claude-0/parent-target/release/series-server 60 18 > lab/reports-in-server/rows/ws-timed-1224.tsv. Next: verdict into evidence + ADR §10.7, then done.
2026-12-24 02:29 UTC: All steps pushed c4c194385 incl. docs; 27 mutants caught (ledger docs/queue/REPORTS-IN-SERVER-BUILD/mutants.txt). Next: gate --brief --log ledger gate.log, line doc, draft PR into claude/release-v0, done.
2026-12-24 02:25 UTC: Steps 1-5 pushed 8d0c61094: server, start, deploy, page, dev host, lab/visit-report/check.mjs passing (rows/check-1224-in-server.txt). Next: series-check.mjs run, shell mutants, docs (ADR §10 built, deploy/README §Visit reports, defaults, line doc), gate, PR.
2026-12-24 02:19 UTC: Steps 1,2,4 pushed 2b6c75c54: server, start scripts, deploy (nginx receiver out, compose.web-host.yml behind WEB_HOST_NETWORK=1). Server mutants 13/13 caught (/tmp only, to copy to ledger). Next: page (telemetry.js/viewer.js reports_url), dev-server.py, lab/visit-report, browser checks, docs.
2026-12-24 02:14 UTC: Step 1 pushed d2ceb17d0: websocket.rs on hyper, transport/reports.rs, --reports; 176 lib tests pass. Next: mutate the new tests; then step 2 (server-start.sh, series-root.sh reports_url), step 3 page, step 4 deploy, step 5 dev-server/lab check, docs.
2026-12-24 02:09 UTC: Plan: (1) server: websocket.rs on hyper (upgrade + POST), new transport/reports.rs (typed check, rate 2/min burst 5 per address, 64 MiB/day cap, writer thread, visits-<date>.log), --reports <dir>; (2) server-start.sh + series-root.sh write reports_url when VISIT_REPORTS=1 and /supplied cert (WS_URL base /id/visit-report, else WT_URL visit-report); (3) telemetry.js/viewer.js: offer = reports_url present; (4) deploy: nginx receiver + tests out, server mounts /reports, deploy.sh chowns it, compose.web-host.yml behind .env WEB_HOST_NETWORK=1 (off); (5) dev-server.py, lab/visit-report/check.mjs, checks to the server; (6) docs ADR §10 built, README §Visit reports, line doc. Next: step 1.
2026-12-24 02:06 UTC: Branch claude/reports-in-server-build = release-v0 8d8f81d40 + reports-in-server merged (485b7567f). Next: read websocket.rs, server-start.sh, telemetry.js, nginx parts; build step 1 (hyper listener + POST).
2026-12-24 02:06 UTC: claimed. Next: the brief.

## Result

Done 2026-12-24: built on `claude/reports-in-server-build` `77ada80fa`, draft PR 795 into `claude/release-v0`; no host deployed. ADR telemetry §10.7.
Server: the WebSocket's listener on hyper; a `POST` under `--reports` kept by type (JSON object, schema 1-4, never automated), 1 per 30 s per address after 5, 64 MiB a day, one thread writing `visits-<UTC date>.log`, the body whole. Start scripts write `reports_url`; the page offers and sends only there, its `GET` gone; nginx's receiver and its tests removed; `WEB_HOST_NETWORK=1` (off) puts web on the host's network for 443-only readers.
Checked (this container, loopback, behaviour): server tests, deploy tests, `lab/visit-report/check.mjs` end to end, `series-check.mjs`, run_wire's ts and ws parts; 27 mutants caught (`docs/queue/REPORTS-IN-SERVER-BUILD/mutants.txt`). `gate.sh --quick` stops at its prerequisites here (no WASM build); its steps run one by one (`steps.txt`); no CI runs on this branch.
Timed (measured, pre-registered, 60 rounds interleaved): the WebSocket's first picture and fill within the parent's noise floor; a first run of 18 read over on the fill by its median rule, from two modes, kept as is.
Lines (physical): server product +257 against about +130 estimated (the date, the writer, the types); nginx and entrypoint −41 against −44; tests: server +233, nginx's −96.
Change-over on a host running nginx's receiver: (1) `deploy.sh <commit>`; it hands the volume's folder to uid 10001 (not `visits.log`) and starts; (2) nothing in `deploy/.env` changes (`VISIT_REPORTS` keeps its meaning); (3) read `visits.log` and `visits-*.log` together. A rollback's nginx still writes `visits.log`.
A page older than the server: its `GET /visit-report` is now 404, so it offers and sends nothing, losing no report; one open across the restart that had already offered sends its next report to nginx, answered 404 (derived: at most its remaining sends that visit).
Found: with `WT_PORT=443` the beacon needs `:4433` in `connect-src` as the WebSocket does (WS-CSP-PORT-443, which will conflict on `deploy/entrypoint_test.sh`); behind the tunnel the reports' rate is host-wide as the WebSocket's admission is (WS-TUNNEL-ONE-ADDRESS covers both). The environment appends a "Generated by" footer to PR bodies; not removable here.
In plain words: until now nginx, the web server, read each report, judged it with two regular expressions and wrote it. Now our own server does: the page sends the report to the address it already uses for pictures, the server checks it as typed JSON, limits each address and each day, and writes one file a day. nginx only serves the page. Readers whose network allows only the usual web port lose their reports unless the host turns on the option that puts nginx on the host's network.
Owner: nothing to decide; whether the demo host sets `WEB_HOST_NETWORK=1` is yours when it is next deployed.
