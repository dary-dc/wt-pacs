state: done
started: 2026-12-24 13:09 UTC
heartbeat: 2026-12-24 13:26 UTC
by: s4VHK2v5
outputs: claude/by-hand-reports, af18cf444, PR 818

## Resume

2026-12-24 13:14 UTC: d519331b2 on claude/by-hand-reports: page and by-hand.yml keep reports in the server (images built on the runner: none in the registry for these commits). Next: read by-hand.yml's run on d519331b2 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/by-hand-reports), then the mutant branch claude/by-hand-reports-mutant (start() without VISIT_REPORTS), then results into server-alone.md, line doc, draft PR.
2026-12-24 13:09 UTC: claimed. Next: the brief.

## Result

Done. `claude/by-hand-reports` `af18cf444`, draft PR 818 into `claude/reports-in-server-build` (from `8c14ea0d5`; it merges cleanly onto the tip `6280cb2bf`, and the line docs are within size there).
Plan (a), as compose does it: the server's container gets `VISIT_REPORTS` and `/var/lib/wt-pacs-reports` at `/reports` (uid 10001, 0700). The site's receiver, its inner listen, `INNER`, the nginx worker-user folder and the log reopen are gone. Step 9 posts to the `reports_url` the transport file names, and with 0 checks that none is named. No `/id/` tunnel and no `--websocket-behind-proxy`, because the page dials the server's TCP 4433 directly.
by-hand.yml (*measured*, run 51592451849 at `d519331b2`) is green on all four runners: x86-64 1.24.0 with reports on and off, ARM64 1.31.11, and x86-64 1.28.0 without HTTP/2. Team reports kept: 1 then 2. No automated report was kept. Chromium got 3/3 frames exact over WT and WS. The host matched its starting state after the undo. Mutant (server without `VISIT_REPORTS`, run 51592554729): red at step 9. Raw rows: `docs/queue/BY-HAND-REPORTS-IN-SERVER/`.
Limits: the registry has no image of these commits (image.yml builds on the release branch only), so the workflow builds OLD and NEW on each runner and loads them where the page pulls. The pull itself and a day's rollover were not run. The local gate stopped at its prerequisites (no built WASM client). No product code changed.
Evidence: `docs/design/deploy-from-zero/server-alone.md` §Reports kept by the server, with the two 12-23 sections marked superseded for the reports.
For the owner, in plain words: a hand-installed host now stores visit reports the same way the standard deploy does, inside the server, in one folder on the host, one file a day. nginx only serves the page. The page's own commands were run end to end on four fresh machines and passed, and a deliberately broken version failed where it should.
