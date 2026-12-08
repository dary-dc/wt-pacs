state: started
started: 2026-12-08 18:50 UTC
heartbeat: 2026-12-08 18:50 UTC
by: 34548dd7
outputs: (pending) claude/release-v0
## Resume
2026-12-08 18:50 UTC: claimed. Next: in a fresh worktree of claude/release-v0, `git merge --no-ff` each reviewed commit:
claude/v0-renew-fix 791f7e1db, claude/v0-readme-fix 5b5ced4d6, claude/v0-test-gaps 88ef3e22d (keep both entries in
docs/lines/release.md's first line), claude/lab-host-scrub-dashed b8aa922c1, claude/v0-front-door-leaks 812979b3a; then
`PYTHON=.venv/bin/python scripts/gate.sh` on the merged tree; push only when green.
