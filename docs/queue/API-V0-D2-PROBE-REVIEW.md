state: started
started: 2026-12-09 13:36 UTC
heartbeat: 2026-12-09 13:37 UTC
by: m8CRuwFa
outputs: findings in this file; scratch in docs/queue/API-V0-D2-PROBE-REVIEW/
## Resume
Read so far (claude/api-v0-d2 at deb80c254 against 5ae01d87e): the diff in client/ and lab/; every View caller found (only
client/viewer/viewer.js makes one; lab/viewer/hooks.js and levers.js hold the moved calls); m1 drafted: client/view/clock.js
still accepts source "posted" (ticks from the page), dead with tick gone.
Next: scripts/gate.sh --quick on the tip in a worktree (git worktree add /tmp/claude-0/d2 origin/claude/api-v0-d2 --detach),
then the per-commit claims (a3907b5fb, 26f976163 comment budget only, 281f35ae1), two mutants of my own on the door.
## Result
