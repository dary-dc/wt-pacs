state: started
started: 2026-12-23 15:47 UTC
heartbeat: 2026-12-23 16:05 UTC
by: G6dp94Nj
outputs: claude/host-by-hand 59c23623d

## Resume

2026-12-23 16:05 UTC: Run 51376581219: ARM64 nginx.org and x86-64 no-http2 green end to end (host as found, other site one answer); x86-64 distro failed in setup (nginx restart), fixed 59c23623d. Next: confirm the rerun, open draft PR into claude/deploy-from-zero, line doc release.md (size!), ledger done.
2026-12-23 16:02 UTC: Run 2: steps 0-7 pass on all three (healthy); found: under EVERY_SERIES no read_ring= banner line (page fixed, dd5380f84). Waiting on run 51376127347; next: read it, then server-alone.md §Run by hand, line doc, draft PR.
2026-12-23 15:56 UTC: Pushed 915e3fcba: deploy/BY-HAND.md, .github/workflows/by-hand.yml, README pointer. Next: read the by-hand workflow run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/host-by-hand), fix, then server-alone.md §Run by hand, line doc, draft PR into claude/deploy-from-zero.
2026-12-23 15:51 UTC: Claimed; writing deploy/BY-HAND.md and .github/workflows/by-hand.yml on claude/host-by-hand (from origin/claude/deploy-from-zero); images used: 2e57ee97 then d38be878 (both platforms, public). Next: push, read the workflow's run.
2026-12-23 15:47 UTC: claimed. Next: the brief.

## Result
