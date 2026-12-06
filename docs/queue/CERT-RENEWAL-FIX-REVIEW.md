state: started
started: 2026-12-06 05:10 UTC
heartbeat: 2026-12-06 05:14 UTC
by: nQqPXyJM
outputs: findings here and in PR 500's body (pending)
## Resume
Read: the fix's diff 7a67fdade..a985c55f9 (deploy/renew.sh, renew_test.sh, README, line doc; nothing else). renew_test.sh passes; seven
mutants run (M6, exit 1 on another domain, survives: minor). The README's own ln -s and .env lines run against a temp hooks folder
(stub docker): certbot's call through the link copies and restarts, another domain's leaves all alone. Next: scripts/gate.sh --quick
in the worktree /tmp/claude-0/cr (origin/claude/cert-renewal), then findings here and in PR 500's body.
