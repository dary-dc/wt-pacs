state: started
started: 2026-12-06 04:21 UTC
heartbeat: 2026-12-06 04:23 UTC
by: LA7avje3
outputs: claude/code-fresh (from claude/release-2026-12-07), not yet pushed
## Resume
Read: docs/client/evidence/stale-client-code.md (STALE-CODE, 11-23: options no-cache / build key / neither, request counts measured),
deploy/nginx/wt-pacs.conf.template, server/dev-server.py, deploy/web-files.sh, client/viewer/index.html (12 modulepreload, 4 preload).
Leaning (theory): no-cache on modules adds about one round trip per link of the worker chain on a warm open; the build key costs
none warm. Next: the options page at docs/client/evidence/stale-client-code.md (a dated section), then the build on claude/code-fresh
(worktree /home/user/cf from origin/claude/release-2026-12-07 972b5fe3b).
