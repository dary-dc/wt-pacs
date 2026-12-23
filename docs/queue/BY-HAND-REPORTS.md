state: done
started: 2026-12-23 17:26 UTC
heartbeat: 2026-12-23 17:47 UTC
by: 9wba7FXo
outputs: claude/host-by-hand 07d98c371 (PR 758); claude/host-by-hand-reports-mutant 7b082f386 (mutant, no PR)

## Resume

2026-12-23 17:43 UTC: 07d98c371 pushed (docs, artifact names; rebased over another row's 59896d4e3 on the same branch); by-hand run at 07d98c371 in progress. Next: read it, then ledger done
2026-12-23 17:39 UTC: run 51395469936 at de2b231cb: 3 green (x86 1.24.0 + browser, ARM nginx.org, x86 no-http2 + browser); REPORTS=0 entry failed in setup (443 in use at nginx restart), failed job re-run. Mutant run 51395507554 red at step 9's 204. Next: read rerun, artifacts, write server-alone.md results
2026-12-23 17:32 UTC: page+workflow de2b231cb pushed on claude/host-by-hand; mutant on claude/host-by-hand-reports-mutant. Next: read by-hand runs (gh api repos/dary-dc/wt-pacs/actions/runs?branch=...), fix, then server-alone.md results, line doc, done
2026-12-23 17:30 UTC: claimed; brief read. Next: page() with VISIT_REPORT into /var/lib/wt-pacs-reports, certbot hook, by-hand.yml NEW/OLD, report lines, browser check, on claude/host-by-hand
2026-12-23 17:26 UTC: claimed. Next: the brief.

## Result

Done on `claude/host-by-hand` (PR 758 updated; `de2b231cb` page and proof, `07d98c371` results); not merged, BY-HAND-REPORTS-REVIEW next.
Page: `page()` renders the web image's own `visit-report.conf` with its log in `/var/lib/wt-pacs-reports` (root, 0700), opened by nginx's root master; `REPORTS=0` renders none (`GET /visit-report` 404). `check()` asks for the 204 (or 404). The folder is on *What lands*; its undo is a separate block after the line "copy visits.log off the host first". Step 4 adds a certbot deploy hook (acts only for `CHAIN`'s lineage: the two `install` lines and `docker restart`), certbot's docs quoted verbatim.
Proof (*measured*, GitHub runners, `by-hand.yml` at `07d98c371`, run 51397703449, all four green): x86-64 nginx 1.24.0, ARM64 nginx.org mainline, x86-64 1.28.0 without HTTP/2, plus x86-64 1.24.0 with `REPORTS=0`. Install `d38be878b`, renew + hook, update to `f893d7743`: a team's report is 1 line, an automated one none; way back: 2 lines; update again, keep; then `check.mjs` at `f893d7743` in Chromium drew the grey series 3/3 exact over WebTransport and over the WebSocket, CA trusted by NSS, no flag (1.24.0 and no-HTTP/2 runners); every undo, host as found, the other site one answer throughout. `REPORTS=0`: 404 and 0 lines.
Mutant: `VISIT_REPORT=` emptied, red at step 9's 204 (run 51395507554, branch `claude/host-by-hand-reports-mutant`).
Steps' order for someone following the page: 0 settings, 1 read only, 2 folders (with the reports' folder), 3 series, 4 certificate (+ certbot hook), 5 io_uring profile, 6 images and page, stop and read; 7 server, 8 nginx site, 9 check. Without the transport during an update: 4.2 s from `docker stop` to `healthy` on every runner (the health check polls every 2 s, so the server may answer sooner: theory).
Limits: runners' loopback, a test CA, the gate's 3-frame grey series, SwiftShader, Chromium only, certbot itself not run. A first run's `REPORTS=0` job failed in the workflow's own setup (443 in use at nginx restart, before any page step), green on re-run and at `07d98c371`.
Found beside: another row pushed `59896d4e3` to the same branch mid-row; rebased, no conflict but the line doc. Local gate not run (no WASM build in this container); comment budget ok; line doc 12 286 bytes on the merge onto `claude/deploy-from-zero`.
For the owner: the by-hand guide now keeps the reports your users choose to send, in one folder only root can read, and keeps them through updates and roll-backs; set REPORTS=0 to offer none. A certificate renewal is handled by one hook file if the host uses certbot. A robot followed the guide on four machines and a real Chromium opened a series through it both ways; the users lose the transport for about 4 seconds during an update.
