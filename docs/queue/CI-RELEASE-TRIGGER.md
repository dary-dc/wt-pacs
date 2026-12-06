state: started
started: 2026-12-06 04:46 UTC
heartbeat: 2026-12-06 04:47 UTC
by: LdUNo7da
outputs: claude/ci-release-trigger 0492a60ae (gate.yml: claude/release-* on push); probe branch claude/release-ci-probe at the same commit; not merged
## Resume
Done (pushed): 0492a60ae adds 'claude/release-*' to gate.yml's on.push.branches; nothing dropped (each old base has open PRs not
carried by any release, listed in the result). Pushed the same commit as claude/release-ci-probe at 04:47 UTC to show a push run.
Next: gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/release-ci-probe ; wait for gate and deploy jobs; record run id and
conclusion; line doc docs/lines/release.md line 3 on claude/ci-release-trigger; result.
## Result
